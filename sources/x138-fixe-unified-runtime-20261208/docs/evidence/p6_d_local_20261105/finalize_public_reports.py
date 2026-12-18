"""Local-only repair of public report references; never changes originals."""
from pathlib import Path
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[3]
PUBLIC=ROOT/'docs/evidence/p6_public_20261105'
manifest_path=PUBLIC/'PUBLICATION_MANIFEST.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
def clean(text):
    text=text.replace(str(ROOT),'<CLONE>').replace(ROOT.as_posix(),'<CLONE>')
    text=re.sub(r'[A-Za-z]:[\\/]+[^\s`"<>\r\n]+','<REDACTED_ABSOLUTE_PATH>',text)
    text=re.sub(r'\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b','<REDACTED_IDENTIFIER>',text)
    return re.sub(r'\b(?:DESKTOP|LAPTOP)-[A-Za-z0-9_-]+\b','REDACTED_HOST',text)
for report in [e for e in manifest['entries'] if e['public_path'].startswith('docs/public_p6/')]:
    text=clean((ROOT/report['original_path']).read_text(encoding='utf-8-sig'))
    for entry in sorted(manifest['entries'],key=lambda e:len(e['original_path']),reverse=True):
        if not entry['original_path'].startswith('docs/evidence/'):continue
        source=entry['original_path'];dest=entry['public_path']
        text=text.replace(source,dest)
        text=text.replace(source.replace('/','\\'),dest.replace('/','\\'))
        # Standalone relative references in public reports live one directory down.
        text=re.sub(r'(?<![/\w])'+re.escape(source.removeprefix('docs/')),
                    '../'+dest.removeprefix('docs/'),text)
    text=re.sub(r'docs/evidence/p6(?:_reconciliation|_c)?_20261105/checkpoint\.json',
                'LOCAL_ONLY_CHECKPOINT (excluded from publication)',text)
    notice=('> Public derivative: personal paths/identifiers redacted; originals and snapshots remain local. '
            'Historical validator output directories mentioned below are local reproduction paths. '
            'Published evidence and original/public SHA mappings: '
            '[publication index](../evidence/p6_public_20261105/README.md).\n\n')
    output=(notice+text).encode('utf-8')
    (ROOT/report['public_path']).write_bytes(output)
    report['public_sha256']=hashlib.sha256(output).hexdigest()
    report['transformation']+=';PUBLIC_FILE_REFERENCES_REMAPPED;LOCAL_CHECKPOINTS_EXPLICITLY_EXCLUDED'
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
selection_path=ROOT/'docs/evidence/p6_d_local_20261105/selection.json'
selection=json.loads(selection_path.read_text(encoding='utf-8'))
readme='docs/evidence/p6_public_20261105/README.md'
selection['public_files'].append(readme)
selection['total_files']+=1
selection_path.write_text(json.dumps(selection,indent=2),encoding='utf-8')
print('Public report references finalized; originals untouched')
