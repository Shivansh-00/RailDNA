"""WebSocket endpoints for real-time train tracking."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from starlette.websockets import WebSocketState

from app.services.live_train_service import LiveTrainService

logger = logging.getLogger("raillive.ws")
router = APIRouter()

# Track active connections per train for broadcasting
_connections: dict[str, set[WebSocket]] = {}


def _ws_is_open(ws: WebSocket) -> bool:
    """Check if a WebSocket connection is still open."""
    return ws.client_state == WebSocketState.CONNECTED and ws.application_state == WebSocketState.CONNECTED


@router.websocket("/ws/train/{train_number}")
async def ws_train_status(websocket: WebSocket, train_number: str, interval: int = Query(default=15, ge=5, le=60)):
    """Stream real-time train status updates via WebSocket.

    Connect to /ws/train/12301?interval=15 to receive status updates every 15 seconds.
    """
    await websocket.accept()

    if train_number not in _connections:
        _connections[train_number] = set()
    _connections[train_number].add(websocket)

    service = LiveTrainService()
    logger.info("WebSocket connected for train %s (interval=%ds)", train_number, interval)

    try:
        while True:
            # Check connection is still alive before doing work
            if not _ws_is_open(websocket):
                break

            try:
                status = await service.get_live_status(train_number)
                if _ws_is_open(websocket):
                    await websocket.send_json(status.model_dump())
            except WebSocketDisconnect:
                break
            except Exception as exc:
                logger.warning("Error fetching status for %s: %s", train_number, exc)
                if _ws_is_open(websocket):
                    try:
                        await websocket.send_json({"error": str(exc), "train_number": train_number})
                    except Exception:
                        break

            # Wait, but also listen for client messages (ping/close)
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=interval)
            except asyncio.TimeoutError:
                # Normal – no message in interval, loop and send next update
                pass
            except WebSocketDisconnect:
                break
            except Exception:
                break

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected for train %s", train_number)
    except Exception as exc:
        logger.debug("WebSocket closed for train %s: %s", train_number, type(exc).__name__)
    finally:
        _connections.get(train_number, set()).discard(websocket)
        if not _connections.get(train_number):
            _connections.pop(train_number, None)
        # Attempt graceful close
        try:
            if _ws_is_open(websocket):
                await websocket.close()
        except Exception:
            pass


@router.websocket("/ws/dashboard")
async def ws_dashboard(websocket: WebSocket, interval: int = Query(default=30, ge=10, le=120)):
    """Stream popular trains dashboard updates."""
    await websocket.accept()
    service = LiveTrainService()
    logger.info("Dashboard WebSocket connected (interval=%ds)", interval)

    try:
        while True:
            if not _ws_is_open(websocket):
                break

            try:
                trains = await service.get_popular_trains()
                if _ws_is_open(websocket):
                    await websocket.send_json({
                        "type": "dashboard_update",
                        "trains": [t.model_dump() for t in trains],
                        "count": len(trains),
                    })
            except WebSocketDisconnect:
                break
            except Exception as exc:
                logger.warning("Dashboard WS error: %s", exc)
                if _ws_is_open(websocket):
                    try:
                        await websocket.send_json({"type": "error", "message": str(exc)})
                    except Exception:
                        break

            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=interval)
            except asyncio.TimeoutError:
                pass
            except WebSocketDisconnect:
                break
            except Exception:
                break

    except WebSocketDisconnect:
        logger.info("Dashboard WebSocket disconnected")
    except Exception as exc:
        logger.debug("Dashboard WebSocket closed: %s", type(exc).__name__)
    finally:
        try:
            if _ws_is_open(websocket):
                await websocket.close()
        except Exception:
            pass
