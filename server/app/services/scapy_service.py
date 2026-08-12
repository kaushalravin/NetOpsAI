import logging
import threading
from typing import Callable, Optional
from scapy.all import sniff

logger = logging.getLogger(__name__)

class ScapyService:
    def __init__(self):
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self.interface: Optional[str] = None
        self.callback: Optional[Callable] = None

    def start(self, interface: str, callback: Callable):
        if self._thread and self._thread.is_alive():
            logger.warning("Scapy capture is already running.")
            return

        self._stop_event.clear()
        self.interface = interface
        self.callback = callback

        self._thread = threading.Thread(
            target=self._run,
            name="ScapySnifferThread",
            daemon=True
        )
        self._thread.start()
        logger.info(f"Scapy capture thread started for interface {interface}.")

    def _run(self):
        logger.info(f"Entering Scapy sniff loop on interface: {self.interface}")
        from app.services.flow_manager import flow_manager
        try:
            while not self._stop_event.is_set():
                # Sniff with a short timeout to check the stop_event regularly
                # store=False is used to prevent Scapy from retaining packet history in memory
                sniff(
                    iface=self.interface,
                    prn=self.callback,
                    store=False,
                    timeout=1
                )
                # Periodic checks for expired flows in background thread
                flow_manager.check_expired_flows()
        except Exception as e:
            logger.error(f"Error encountered in Scapy sniff thread: {e}")
        finally:
            logger.info("Cleaning up remaining flows...")
            flow_manager.finalize_all()
            logger.info("Scapy sniff thread has terminated.")

    def stop(self):
        if not self._thread or not self._thread.is_alive():
            logger.warning("Scapy capture is not running.")
            return

        logger.info("Signaling Scapy sniff thread to stop...")
        self._stop_event.set()
        self._thread.join(timeout=3)
        self._thread = None
        self.interface = None
        self.callback = None
        logger.info("Scapy capture thread stopped.")

scapy_service = ScapyService()
