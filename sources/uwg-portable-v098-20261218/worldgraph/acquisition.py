"""Opt-in, allowlisted, read-only acquisition. Responses are temporary."""
from __future__ import annotations
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, urljoin, parse_qsl, urlunsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.request import HTTPSHandler, ProxyHandler
import http.client
import hashlib, ipaddress, socket, ssl, threading, time, json, os, re
import certifi
from .errors import AcquisitionDenied, AcquisitionError
from .contracts import identifier, stable_identifier

class SourceRegistry:
    """Explicit exact-host registry. Wildcards and implicit discovery are refused."""
    def __init__(self, hosts=(), file_roots=()):
        self._hosts={}; self._file_roots=[]; self._requests={}; self._rate_lock=threading.Lock()
        for host in hosts: self.register(host)
        for root in file_roots: self.register_file_root(root)
    def register(self, host: str, *, domains=(), access_method="https_get", source_type="web", requests_per_minute=30, license="unassessed", terms_url=None, attribution=None, provider=None, independence_group=None, source_role="unassessed", parent_source_uris=()):
        host=host.lower().rstrip(".")
        if not host or "*" in host or "/" in host: raise ValueError("Register an exact DNS hostname")
        if requests_per_minute < 1 or requests_per_minute > 120: raise ValueError("requests_per_minute must be between 1 and 120")
        if source_role not in {"primary","secondary","unassessed"}: raise ValueError("source_role must be primary, secondary or unassessed")
        parents=list(parent_source_uris)
        if any(not isinstance(value,str) or not value.startswith("https://") for value in parents): raise ValueError("parent_source_uris must contain HTTPS URLs")
        provider_name=str(provider or "")
        self._hosts[host]={"host":host,"domains":list(domains),"access_method":access_method,"source_type":source_type,"requests_per_minute":requests_per_minute,"license":str(license or "unassessed"),"terms_url":terms_url,"attribution":attribution,"provider":provider_name,"independence_group":str(independence_group or provider_name),"source_role":source_role,"parent_source_uris":parents}
    def permits(self, host: str) -> bool: return host.lower().rstrip(".") in self._hosts
    def hosts(self) -> set[str]: return set(self._hosts)
    def describe(self): return list(self._hosts.values())
    def register_file_root(self, root):
        path=Path(root).resolve(strict=True)
        if not path.is_dir(): raise ValueError("Authorized file root must be a directory")
        self._file_roots.append(path)
    def file_roots(self): return tuple(self._file_roots)
    def before_request(self, host):
        """Apply a per-host rolling minute quota and minimum request spacing."""
        host=host.lower().rstrip(".")
        policy=self._hosts.get(host)
        if policy is None: raise AcquisitionDenied(f"Destination host is not allowlisted: {host}")
        now=time.monotonic(); window=60.0; min_gap=window/policy["requests_per_minute"]
        with self._rate_lock:
            recent=[stamp for stamp in self._requests.get(host,[]) if now-stamp<window]
            delay=max(0.0,min_gap-(now-recent[-1])) if recent else 0.0
            if len(recent)>=policy["requests_per_minute"]:
                delay=max(delay,window-(now-recent[0]))
            if delay>0: time.sleep(delay); now=time.monotonic(); recent=[stamp for stamp in recent if now-stamp<window]
            if len(recent)>=policy["requests_per_minute"]: raise AcquisitionError("Per-host request quota exceeded")
            recent.append(now); self._requests[host]=recent

@dataclass
class AcquiredContent:
    url: str; text: str; media_type: str; content_hash: str; status: int; metadata: dict | None = None
    source_id: str = ""; access_conditions: dict | None = None; extraction_limits: list[str] | None = None
    provenance_status: str = "observed_read"
    image_bytes: bytes | None = None  # transient request memory only; never included in persisted contracts
    structured_payload: object | None = None  # parsed transient data; never persist the raw payload

def _structured_payload(raw: str, media: str):
    try:
        if media=="application/json" or media.endswith(("+json","/json")):
            value=json.loads(raw)
            return value if isinstance(value,(dict,list)) else None
        if media in {"application/xml","text/xml"} or media.endswith("+xml"):
            from xml.etree import ElementTree
            root=ElementTree.fromstring(raw)
            def walk(element,depth=0):
                if depth>16: return None
                result={"@attributes":dict(element.attrib)} if element.attrib else {}
                for child in list(element):
                    key=child.tag.rsplit("}",1)[-1]; item=walk(child,depth+1)
                    if key in result: result[key]=result[key]+[item] if isinstance(result[key],list) else [result[key],item]
                    else: result[key]=item
                text=(element.text or "").strip()
                if text: result["#text"]=text[:4000]
                return result or text
            return {root.tag.rsplit("}",1)[-1]:walk(root)}
        if media in {"text/csv","text/tab-separated-values"}:
            import csv,io
            return list(csv.DictReader(io.StringIO(raw),delimiter="\t" if media.endswith("tab-separated-values") else ","))[:500]
    except Exception:
        return None
    return None

def _extract_media(body: bytes, media_type: str, *, max_pages: int=1000) -> tuple[str,dict]:
    if media_type=="application/pdf":
        from io import BytesIO
        from pypdf import PdfReader
        reader=PdfReader(BytesIO(body),strict=False)
        if reader.is_encrypted: raise AcquisitionError("Encrypted PDF is not readable without an explicit password flow")
        if len(reader.pages)>max_pages: raise AcquisitionError(f"PDF page count exceeds limit {max_pages}")
        pages=[page.extract_text() or "" for page in reader.pages]
        metadata={"page_count":len(reader.pages),"text_page_count":sum(bool(value.strip()) for value in pages),"empty_text_pages":[index+1 for index,value in enumerate(pages) if not value.strip()][:200],"title":reader.metadata.title if reader.metadata else None,"author":reader.metadata.author if reader.metadata else None,"extractor":"pypdf"}
        return "\n".join(f"\n[page {index+1}]\n{value}" for index,value in enumerate(pages)),metadata
    if media_type.startswith("image/"):
        from io import BytesIO
        from PIL import Image, ImageStat
        try:
            with Image.open(BytesIO(body)) as image:
                width,height=image.size
                if width*height>50_000_000: raise AcquisitionError("Image exceeds 50 megapixel limit")
                image.load()
                thumbnail=image.convert("RGB"); thumbnail.thumbnail((256,256))
                stats=ImageStat.Stat(thumbnail)
                histogram=image.histogram()
                metadata={"format":image.format,"width":width,"height":height,"mode":image.mode,"aspect_ratio":round(width/height,4),"mean_rgb":[round(v,2) for v in stats.mean],"histogram_bins":len(histogram),"extractor":"pillow-statistics","semantic_recognition":False}
                return (f"Structural image analysis: format={image.format}; width={width}; height={height}; "
                        f"mode={image.mode}; aspect_ratio={width/height:.4f}; mean_rgb={[round(v,2) for v in stats.mean]}; "
                        f"histogram_bins={len(histogram)}; no object recognition or OCR performed."),metadata
        except Exception as exc: raise AcquisitionError(f"Image decoding failed: {exc}") from exc
    return "",{}

class _TextExtractor(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]; self.skip=0; self._skip_stack=[]; self.in_title=False; self.in_heading=False; self.title_parts=[]; self.metadata={}; self._json_ld_depth=0; self._json_ld=[]; self.json_ld=[]; self._main_seen=False; self._main_depth=0; self.skipped_figures=0
    def handle_starttag(self,tag,attrs):
        values=dict(attrs)
        if tag=="script" and values.get("type","").lower()=="application/ld+json": self._json_ld_depth+=1; self._json_ld=[]
        if tag=="main":
            if not self._main_seen: self.parts.clear()
            self._main_seen=True; self._main_depth+=1
        classes=set(str(values.get("class","")).casefold().split())
        role=str(values.get("role","")).casefold()
        labelled_media_link=tag=="a" and str(values.get("aria-label", "")).casefold() in {"media link", "view media details"}
        structural_skip=tag in {"script","style","noscript","iframe","nav","header","footer","button","form","aside","svg","template","figure"} or bool(classes & {"search","site-header","site-footer","navigation","breadcrumbs","breadcrumb","media-link","d-media-copyright"}) or role in {"navigation","search"} or labelled_media_link
        if tag=="figure": self.skipped_figures+=1
        if structural_skip:
            self.skip+=1; self._skip_stack.append(tag)
        if tag=="title": self.in_title=True
        if not self.skip and not self.in_title and (not self._main_seen or self._main_depth>0):
            if tag in {"h1","h2","h3","h4"}: self.parts.append("\n## "); self.in_heading=True
            elif tag in {"p","li","tr","pre","blockquote","section","article","br"}: self.parts.append("\n")
        if tag=="meta":
            values=dict(attrs); key=values.get("name") or values.get("property")
            if key and values.get("content") and (key.lower() in self.metadata or len(self.metadata)<100): self.metadata[key.lower()]=values["content"][:500]
    def handle_endtag(self,tag):
        if tag=="script" and self._json_ld_depth:
            self._json_ld_depth-=1
            try: self.json_ld.append(json.loads("".join(self._json_ld)))
            except json.JSONDecodeError: pass
        if self._skip_stack and self._skip_stack[-1]==tag:
            self._skip_stack.pop(); self.skip=max(0,self.skip-1)
        if tag=="title": self.in_title=False
        if tag=="main": self._main_depth=max(0,self._main_depth-1)
        in_content=not self._main_seen or self._main_depth>0
        if not self.skip and in_content:
            if tag in {"h1","h2","h3","h4"}: self.parts.append("\n"); self.in_heading=False
            elif tag in {"p","li","tr","pre","blockquote","section","article"}: self.parts.append("\n")
    def handle_data(self,data):
        if self._json_ld_depth: self._json_ld.append(data); return
        if self.in_title and data.strip(): self.title_parts.append(data.strip())
        if not self.skip and not self.in_title and (not self._main_seen or self._main_depth>0) and data.strip(): self.parts.append(data.strip()+" ")

def _extract_text(raw: str, media: str):
    metadata={"extractor":"text-decoder"}
    if "html" in media:
        parser=_TextExtractor(); parser.feed(raw); text="".join(parser.parts)
        structured=[]
        for item in parser.json_ld[:20]:
            if isinstance(item,dict):
                structured.append({key:item[key][:500] if isinstance(item[key],str) else item[key] for key in ("@type","name","headline","description","datePublished","dateModified","author","url","identifier") if key in item and isinstance(item[key],(str,int,float,bool))})
        page_title=" ".join(parser.title_parts)
        page_title=re.sub(r"(?:\s+Search)+\s*$","",page_title,flags=re.I).strip()
        metadata={"title":page_title[:500],"meta":parser.metadata,"structured_data":structured,"extractor":"html.parser","main_content_selected":parser._main_seen,"figures_skipped":parser.skipped_figures,"media_attribution_text_excluded_with_figure":parser.skipped_figures>0}
    elif media=="application/json" or media.endswith("+json") or media.endswith("/json"):
        try: parsed=json.loads(raw)
        except json.JSONDecodeError as exc: raise AcquisitionError(f"Invalid JSON source: {exc}") from exc
        leaves=[]
        def flatten(value,path="$",depth=0):
            if len(leaves)>=5000 or depth>12: return
            if isinstance(value,dict):
                for key,child in list(value.items())[:500]: flatten(child,f"{path}.{str(key)[:100]}",depth+1)
            elif isinstance(value,list):
                for index,child in enumerate(value[:500]): flatten(child,f"{path}[{index}]",depth+1)
            elif value is None or isinstance(value,(str,int,float,bool)):
                leaves.append(f"{path}: {str(value)[:1000]}")
        flatten(parsed)
        text="\n".join(leaves); metadata={"extractor":"json-path-flatten","top_level_type":type(parsed).__name__,"top_level_keys":list(parsed)[:100] if isinstance(parsed,dict) else [],"leaf_count":len(leaves)}
    else: text=raw
    return text,metadata

def _result(url,text,media,body,status,metadata,limits,structured_payload=None):
    digest=hashlib.sha256(body).hexdigest()
    parsed=urlparse(url); safe_netloc=parsed.hostname or ""
    if parsed.port: safe_netloc+=f":{parsed.port}"
    # Keep the query for reproducible provenance (e.g. NIST's ``?c`` record
    # selector); credential-like query keys are rejected before every request.
    safe_url=urlunsplit((parsed.scheme,safe_netloc,parsed.path,parsed.query,""))
    return AcquiredContent(safe_url,text,media,digest,status,metadata,stable_identifier("worldgraph.source",safe_url,digest),
        {"mode":"read_only","authentication":"none","retained_original":False},limits,"observed_read",body if media.startswith("image/") else None,structured_payload)

def _decode_source_text(body: bytes, declared_charset: str) -> tuple[str, dict]:
    """Retry UTF-8 only when a source charset label yields clear corruption."""
    charset=str(declared_charset or "utf-8").strip().lower()
    try:
        declared=body.decode(charset,errors="strict")
        declared_error=False
    except (LookupError,UnicodeDecodeError):
        try: declared=body.decode(charset,errors="replace")
        except LookupError: declared=body.decode("utf-8",errors="replace"); charset="utf-8"
        declared_error=True
    markers=("Ã","Â","â€","ðŸ")
    c1_controls=sum(0x80 <= ord(char) <= 0x9F for char in declared)
    suspicious=declared_error or "\ufffd" in declared or c1_controls > 0 or any(marker in declared for marker in markers)
    metadata={"declared_charset":charset,"selected_charset":charset,"decode_recovery":"none",
              "decode_replacement_characters":declared.count("\ufffd"),"decode_c1_control_characters":c1_controls}
    if suspicious:
        try: recovered=body.decode("utf-8-sig",errors="strict")
        except UnicodeDecodeError:
            metadata["decode_recovery"]="strict_utf8_retry_failed; declared decoding retained"
        else:
            old_markers=sum(declared.count(marker) for marker in markers)
            new_markers=sum(recovered.count(marker) for marker in markers)
            recovered_c1=sum(0x80 <= ord(char) <= 0x9F for char in recovered)
            if (recovered.count("\ufffd"),recovered_c1,new_markers) < (declared.count("\ufffd"),c1_controls,old_markers):
                metadata.update({"selected_charset":"utf-8-sig",
                    "decode_recovery":"strict_utf8_retry_for_suspicious_declared_decode",
                    "decode_replacement_characters":recovered.count("\ufffd"),
                    "decode_c1_control_characters":recovered_c1})
                return recovered,metadata
    return declared,metadata

def _validate_destination(url: str, allowed_hosts: set[str]):
    parsed=urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname: raise AcquisitionDenied("Only HTTPS source URLs are permitted")
    if parsed.username is not None or parsed.password is not None: raise AcquisitionDenied("Credentials embedded in source URLs are not permitted")
    sensitive={"token","access_token","api_key","apikey","key","secret","password","signature","sig","auth"}
    if any(key.casefold() in sensitive for key,_ in parse_qsl(parsed.query,keep_blank_values=True)):
        raise AcquisitionDenied("Credential-like query parameters are not permitted")
    try:
        if parsed.port not in {None,443}: raise AcquisitionDenied("Only HTTPS port 443 is permitted")
    except ValueError as exc: raise AcquisitionDenied("Invalid destination port") from exc
    host=parsed.hostname.lower().rstrip(".")
    if host not in {h.lower().rstrip(".") for h in allowed_hosts}: raise AcquisitionDenied(f"Destination host is not allowlisted: {host}")
    try: addresses={item[4][0] for item in socket.getaddrinfo(host,None)}
    except socket.gaierror as exc: raise AcquisitionError(f"DNS lookup failed for {host}: {exc}") from exc
    for address in addresses:
        ip=ipaddress.ip_address(address)
        if not ip.is_global: raise AcquisitionDenied(f"Destination resolves to non-public address: {address}")
    return sorted(addresses)

def acquire(url: str, allowed_hosts: set[str], max_bytes: int=2_000_000, timeout: int=15, *, before_request=None) -> AcquiredContent:
    current=url
    class PinnedHTTPSConnection(http.client.HTTPSConnection):
        def __init__(self,host,*,pinned_ip,**kwargs):
            super().__init__(host,**kwargs); self.pinned_ip=pinned_ip
        def connect(self):
            if self._tunnel_host: raise AcquisitionDenied("HTTPS proxy tunneling is disabled for pinned acquisition")
            sock=socket.create_connection((self.pinned_ip,self.port),self.timeout,self.source_address)
            self.sock=self._context.wrap_socket(sock,server_hostname=self.host)
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl): return None
    class PinnedHTTPSHandler(HTTPSHandler):
        def __init__(self, pinned_ip): super().__init__(context=ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or certifi.where())); self.pinned_ip=pinned_ip
        def https_open(self, req):
            return self.do_open(lambda host,**kwargs:PinnedHTTPSConnection(host,pinned_ip=self.pinned_ip,**kwargs),req,context=self._context)
    for _ in range(6):
        addresses=_validate_destination(current,allowed_hosts)
        host=urlparse(current).hostname or ""
        req=Request(current,headers={"User-Agent":"UniversalWorldGraph/0.17.0 (read-only research; https://github.com/Eaubin08/universal-world-graph)","Accept":"text/html,application/pdf,text/plain,application/json,application/xml,text/xml,*/*"},method="GET")
        response_data=None; redirect_to=None; last_error=None; attempts=0
        # A hostname can resolve to multiple public addresses. Trying only the
        # first (often IPv6) makes otherwise reachable sources fail on hosts
        # without an IPv6 route. Pin and validate every candidate independently.
        for pinned_ip in addresses:
            attempts+=1
            if before_request: before_request(host)
            opener=build_opener(ProxyHandler({}),NoRedirect(),PinnedHTTPSHandler(pinned_ip))
            try:
                response=opener.open(req,timeout=timeout)
                with response:
                    media=response.headers.get_content_type().lower()
                    body=response.read(max_bytes+1)
                    if len(body)>max_bytes: raise AcquisitionError(f"Response exceeded {max_bytes} byte limit")
                    response_data=(media,body,response.status,response.headers.get_content_charset() or "utf-8")
                break
            except HTTPError as exc:
                if exc.code in {301,302,303,307,308} and exc.headers.get("Location"):
                    redirect_to=urljoin(current,exc.headers["Location"])
                    break
                if exc.code in {502,503,504}:
                    last_error=AcquisitionError(f"GET failed with transient HTTP {exc.code}")
                    continue
                raise AcquisitionError(f"GET failed with HTTP {exc.code}") from exc
            except AcquisitionError:
                raise
            except Exception as exc:
                last_error=exc
                continue
        if redirect_to:
            current=redirect_to
            continue
        if response_data is None:
            message=f"GET failed after {attempts} validated public address(es): {last_error}"
            raise AcquisitionError(message) from last_error
        media,body,status,charset=response_data
        if media=="application/pdf" or media.startswith("image/"):
            text,metadata=_extract_media(body,media)
            limits=["PDF text-layer extraction only; OCR is unavailable."] if media=="application/pdf" else ["Technical pixel statistics only; visual object recognition and OCR are unavailable."]
            metadata["validated_address_attempts"]=attempts
            return _result(current,text,media,body,status,metadata,limits)
        raw,decode_metadata=_decode_source_text(body,charset)
        text,metadata=_extract_text(raw,media)
        metadata.update(decode_metadata)
        metadata["validated_address_attempts"]=attempts
        structured=_structured_payload(raw,media)
        limits=["Source body was processed transiently; only extracted representations and metadata may be persisted."]
        if metadata.get("figures_skipped"):
            limits.append("HTML figures, captions and embedded-media attribution blocks were excluded from semantic text extraction; their contents were not interpreted.")
        if metadata.get("extractor")=="json-path-flatten": limits.append("JSON content was bounded to 5,000 scalar values and depth 12.")
        return _result(current,text,media,body,status,metadata,limits,structured)
    raise AcquisitionError("Too many redirects")

def acquire_local_file(path: str, allowed_roots: tuple[Path,...], max_bytes: int=20_000_000) -> AcquiredContent:
    from pathlib import Path
    import mimetypes
    candidate=Path(path).resolve(strict=True)
    if not any(candidate==root or root in candidate.parents for root in allowed_roots):
        raise AcquisitionDenied(f"Local file is outside authorized roots: {candidate}")
    if not candidate.is_file(): raise AcquisitionDenied("Authorized path is not a regular file")
    if candidate.stat().st_size>max_bytes: raise AcquisitionError(f"Local file exceeded {max_bytes} byte limit")
    body=candidate.read_bytes()
    if len(body)>max_bytes: raise AcquisitionError(f"Local file exceeded {max_bytes} byte limit")
    media=mimetypes.guess_type(candidate.name)[0] or "text/plain"
    metadata={}
    structured=None
    if media=="application/pdf" or media.startswith("image/"):
        text,metadata=_extract_media(body,media)
    else:
        raw=body.decode("utf-8-sig",errors="replace"); text,metadata=_extract_text(raw,media); structured=_structured_payload(raw,media)
    limits=["Local file was read from an explicitly authorized root; original bytes were not persisted by acquisition."]
    if media=="application/pdf": limits.append("PDF text-layer extraction only; OCR is unavailable.")
    if media.startswith("image/"): limits.append("Technical pixel statistics only; visual object recognition and OCR are unavailable.")
    return _result(candidate.as_uri(),text,media,body,200,metadata,limits,structured)
