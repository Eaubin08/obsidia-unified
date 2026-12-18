from __future__ import annotations

from periphery.common import ActionCandidate
from sigma.contracts import TradingState

DEFAULT_PRICES = [100 + i * 0.05 for i in range(80)]
DEFAULT_TRADING_STATE = {
    "symbol": "BTC/USDT",
    "prices": DEFAULT_PRICES,
    "highs": [p * 1.002 for p in DEFAULT_PRICES],
    "lows": [p * 0.998 for p in DEFAULT_PRICES],
    "volumes": [1000.0 for _ in DEFAULT_PRICES],
    "spreads_bps": [5.0 for _ in DEFAULT_PRICES],
    "sentiment_scores": [0.05 for _ in DEFAULT_PRICES],
    "event_risk_scores": [0.1 for _ in DEFAULT_PRICES],
    "btc_reference_prices": DEFAULT_PRICES,
    "drawdown": 0.01,
    "exposure": 0.25,
    "slippage_bps": 1.0,
    "order_book_imbalance": 0.0,
}

def build_trading_action(payload: dict) -> ActionCandidate:
    return ActionCandidate(
        action_id=payload.get("action_id", "trading-action"),
        domain="trading",
        actor_id=payload.get("actor_id", "trading-agent"),
        intent=payload.get("intent", "trade_execution_review"),
        action_type=payload.get("action_type", "trade"),
        irreversible=bool(payload.get("irreversible", True)),
        timestamp_plan=payload.get("timestamp_plan", ""),
        timestamp_exec=payload.get("timestamp_exec"),
        payload=payload,
    )

def build_trading_state(payload: dict, *, simulation: bool = False) -> TradingState:
    """
    Construit un TradingState depuis un dictionnaire.

    CONTRAT DE SÛRETÉ STRICT :
    - simulation=True : Utilisé EXCLUSIVEMENT pour la simulation périphérique et les tests historiques.
      Injecte DEFAULT_TRADING_STATE pour compléter les séries de prix manquantes.
    - simulation=False (DÉFAUT P0) : Mode production réel. Aucun défaut synthétique favorable n'est injecté.
      Seuls les champs explicitement présents dans payload sont transmis.
    """
    if simulation:
        data = dict(DEFAULT_TRADING_STATE)
        data.update(payload)
        return TradingState(**data)
    else:
        return TradingState(**payload)
