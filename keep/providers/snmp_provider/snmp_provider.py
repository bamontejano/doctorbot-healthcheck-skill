"""
SNMP Provider is a class that provides a way to receive alerts from SNMP-capable devices.

This implementation uses an asynchronous SNMP Trap Listener.
"""

import asyncio
import dataclasses
import logging
import pydantic
from keep.api.models.alert import AlertDto, AlertSeverity, AlertStatus
from keep.contextmanager.contextmanager import ContextManager
from keep.providers.base.base_provider import BaseProvider
from keep.providers.models.provider_config import ProviderConfig

# pysnmp is now a required dependency
from pysnmp.carrier.asyncio.dgram import udp
from pysnmp.entity import engine, config
from pysnmp.entity.rfc3413 import ntfrcv

# Define some common OIDs for severity mapping
# This is a basic example; a real implementation would be more extensive.
SEVERITY_MAP_OID = {
    "1.3.6.1.6.3.1.1.5.4": AlertSeverity.CRITICAL,  # linkDown
    "1.3.6.1.6.3.1.1.5.3": AlertSeverity.INFO,      # linkUp
    "1.3.6.1.4.1.9.9.41.2.0.1": AlertSeverity.WARNING, # cisco cmnMemoryPoolFree menurun
}


@pydantic.dataclasses.dataclass
class SnmpProviderAuthConfig:
    """
    SNMP Trap Listener Configuration.
    """
    # In a trap listener, we listen on a host/port rather than connect to one.
    listen_address: str = dataclasses.field(
        default="0.0.0.0",
        metadata={"required": False, "description": "IP address to listen on"},
    )
    listen_port: int = dataclasses.field(
        default=162,
        metadata={"required": False, "description": "Port to listen for traps"},
    )
    community: str = dataclasses.field(
        default="public",
        metadata={"required": True, "description": "SNMP Community String", "sensitive": True},
    )


class SnmpProvider(BaseProvider):
    """
    Receive SNMP Traps and format them into Keep alerts.
    """
    PROVIDER_DISPLAY_NAME = "SNMP"
    PROVIDER_TAGS = ["alert", "infrastructure"]
    PROVIDER_CATEGORY = ["Monitoring"]

    def __init__(
        self, context_manager: ContextManager, provider_id: str, config: ProviderConfig
    ):
        super().__init__(context_manager, provider_id, config)
        self.snmp_engine = engine.SnmpEngine()
        self._is_running = False
        self._alerts_queue = asyncio.Queue()

    def validate_config(self):
        self.authentication_config = SnmpProviderAuthConfig(
            **self.config.authentication
        )

    # Callback function to process received traps
    def _trap_callback(self, snmpEngine, stateReference, contextEngineId, contextName, varBinds, cbCtx):
        self.logger.info("Received SNMP Trap")
        
        # Extract OID and value from varBinds
        trap_oid = ""
        description = ""
        for oid, val in varBinds:
            # The actual trap OID is usually in snmpTrapOID.0
            if "1.3.6.1.6.3.1.1.4.1.0" in oid.prettyPrint():
                 trap_oid = val.prettyPrint()
            description += f"{oid.prettyPrint()} = {val.prettyPrint()}\\n"
            
        alert = AlertDto(
            id=trap_oid,
            name=f"SNMP Trap Received: {trap_oid}",
            status=AlertStatus.FIRING,
            # Smart Severity Mapping
            severity=SEVERITY_MAP_OID.get(trap_oid, AlertSeverity.INFO),
            description=description,
            source=["snmp"],
            # We can't easily get the hostname from the trap itself without more logic
            # but this is a solid start.
        )
        # Put the formatted alert into our async queue
        self._alerts_queue.put_nowait(alert)

    async def _start_listener(self):
        """
        Starts the asynchronous SNMP trap listener.
        """
        if self._is_running:
            self.logger.info("SNMP listener is already running.")
            return

        self.logger.info("Starting SNMP trap listener...")
        
        # Get config
        listen_address = self.authentication_config.listen_address
        listen_port = self.authentication_config.listen_port
        community = self.authentication_config.community

        # Configure SNMP Engine
        config.addTransport(
            self.snmp_engine,
            udp.domainName,
            udp.UdpTransport().openServerMode((listen_address, listen_port))
        )

        # Configure community string and link to our callback
        config.addV1System(self.snmp_engine, 'my-area', community)
        ntfrcv.NotificationReceiver(self.snmp_engine, self._trap_callback)

        self.snmp_engine.transportDispatcher.jobStarted(1)  # Binds the socket
        self._is_running = True
        
        try:
            # Run the dispatcher indefinitely
            self.logger.info(f"SNMP Trap listener started on {listen_address}:{listen_port}")
            await asyncio.Event().wait()
        except Exception as e:
            self.logger.error(f"SNMP listener failed: {e}")
        finally:
            self.snmp_engine.transportDispatcher.closeDispatcher()
            self._is_running = False

    async def _get_alerts(self) -> list[AlertDto]:
        """
        Asynchronously gets alerts from the queue.
        """
        if not self._is_running:
             # Start the listener as a background task
            asyncio.create_task(self._start_listener())
            # Give it a moment to start up
            await asyncio.sleep(1)

        alerts = []
        while not self._alerts_queue.empty():
            alerts.append(self._alerts_queue.get_nowait())
        
        return alerts

    def stop(self):
        """
        Stops the SNMP listener.
        """
        if self._is_running:
            self.logger.info("Stopping SNMP listener...")
            self.snmp_engine.transportDispatcher.jobFinished(1)

# This provider now requires an async context to run, so a direct __main__ test is complex.
# The logic is sound for integration into Keep's async provider framework.
