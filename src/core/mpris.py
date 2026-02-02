import logging
import sys

try:
    from gi.repository import GLib, Gio
except ImportError:
    # On Windows, Gio might not be available or functional for D-Bus
    GLib = None
    Gio = None

logger = logging.getLogger(__name__)

MPRIS_INTERFACE_XML = """
<node>
  <interface name='org.mpris.MediaPlayer2'>
    <method name='Raise' />
    <method name='Quit' />
    <property name='CanQuit' type='b' access='read' />
    <property name='CanRaise' type='b' access='read' />
    <property name='HasTrackList' type='b' access='read' />
    <property name='Identity' type='s' access='read' />
    <property name='DesktopEntry' type='s' access='read' />
    <property name='SupportedUriSchemes' type='as' access='read' />
    <property name='SupportedMimeTypes' type='as' access='read' />
  </interface>
  <interface name='org.mpris.MediaPlayer2.Player'>
    <method name='Next' />
    <method name='Previous' />
    <method name='Pause' />
    <method name='PlayPause' />
    <method name='Stop' />
    <method name='Play' />
    <method name='Seek'>
      <arg direction='in' name='Offset' type='x' />
    </method>
    <method name='SetPosition'>
      <arg direction='in' name='TrackId' type='o' />
      <arg direction='in' name='Position' type='x' />
    </method>
    <method name='OpenUri'>
      <arg direction='in' name='Uri' type='s' />
    </method>
    <property name='PlaybackStatus' type='s' access='read' />
    <property name='LoopStatus' type='s' access='readwrite' />
    <property name='Rate' type='d' access='readwrite' />
    <property name='Shuffle' type='b' access='readwrite' />
    <property name='Metadata' type='a{sv}' access='read' />
    <property name='Volume' type='d' access='readwrite' />
    <property name='Position' type='x' access='read' />
    <property name='MinimumRate' type='d' access='read' />
    <property name='MaximumRate' type='d' access='read' />
    <property name='CanGoNext' type='b' access='read' />
    <property name='CanGoPrevious' type='b' access='read' />
    <property name='CanPlay' type='b' access='read' />
    <property name='CanPause' type='b' access='read' />
    <property name='CanSeek' type='b' access='read' />
    <property name='CanControl' type='b' access='read' />
  </interface>
</node>
"""

class MPRISServer:
    def __init__(self, app_window):
        self.app_window = app_window
        
        if sys.platform != "linux" or Gio is None:
            logger.info("MPRIS is not supported on this platform")
            return

        self.registration_ids = []
        self.bus_id = None

        self.node_info = Gio.DBusNodeInfo.new_for_xml(MPRIS_INTERFACE_XML)
        
        Gio.bus_get(Gio.BusType.SESSION, None, self._on_bus_get)

    def _on_bus_get(self, source, result):
        connection = Gio.bus_get_finish(result)
        if not connection:
            logger.error("Failed to connect to session bus for MPRIS")
            return

        self.connection = connection
        
        # Register objects
        for interface in self.node_info.interfaces:
            reg_id = connection.register_object(
                "/org/mpris/MediaPlayer2",
                interface,
                self._handle_method_call,
                self._handle_get_property,
                self._handle_set_property
            )
            self.registration_ids.append(reg_id)

        self.bus_id = Gio.bus_own_name_on_connection(
            connection,
            "org.mpris.MediaPlayer2.CyberRadio",
            Gio.BusNameOwnerFlags.NONE,
            None,
            None
        )
        logger.info("MPRIS server started")

    def _handle_method_call(self, connection, sender, object_path, interface_name, method_name, parameters, invocation):
        logger.debug(f"MPRIS Method call: {interface_name}.{method_name}")
        
        if interface_name == "org.mpris.MediaPlayer2":
            if method_name == "Raise":
                GLib.idle_add(self.app_window.present)
                invocation.return_value(None)
            elif method_name == "Quit":
                GLib.idle_add(self.app_window.close)
                invocation.return_value(None)
        
        elif interface_name == "org.mpris.MediaPlayer2.Player":
            if method_name == "PlayPause":
                GLib.idle_add(self.app_window.toggle_play)
                invocation.return_value(None)
            elif method_name == "Pause":
                # Only pause if not already paused
                if not self.app_window.player.get_is_paused():
                    GLib.idle_add(self.app_window.toggle_play)
                invocation.return_value(None)
            elif method_name == "Play":
                # Only play if paused
                if self.app_window.player.get_is_paused():
                    GLib.idle_add(self.app_window.toggle_play)
                invocation.return_value(None)
            elif method_name == "Stop":
                GLib.idle_add(self.app_window.player.stop)
                invocation.return_value(None)
            elif method_name == "Next":
                GLib.idle_add(self.app_window._play_next_station)
                invocation.return_value(None)
            elif method_name == "Previous":
                GLib.idle_add(self.app_window._play_prev_station)
                invocation.return_value(None)
            else:
                invocation.return_value(None)

    def _handle_get_property(self, connection, sender, object_path, interface_name, property_name):
        if interface_name == "org.mpris.MediaPlayer2":
            if property_name == "CanQuit":
                return GLib.Variant("b", True)
            elif property_name == "CanRaise":
                return GLib.Variant("b", True)
            elif property_name == "HasTrackList":
                return GLib.Variant("b", False)
            elif property_name == "Identity":
                return GLib.Variant("s", "Cyber Radio")
            elif property_name == "DesktopEntry":
                return GLib.Variant("s", "CyberRadio")
            elif property_name == "SupportedUriSchemes":
                return GLib.Variant("as", ["http", "https"])
            elif property_name == "SupportedMimeTypes":
                return GLib.Variant("as", ["audio/mpeg", "audio/ogg", "application/ogg", "audio/x-mpegurl"])

        elif interface_name == "org.mpris.MediaPlayer2.Player":
            if property_name == "PlaybackStatus":
                if not self.app_window.current_station_data:
                    return GLib.Variant("s", "Stopped")
                return GLib.Variant("s", "Paused" if self.app_window.player.get_is_paused() else "Playing")
            elif property_name == "LoopStatus":
                return GLib.Variant("s", "None")
            elif property_name == "Rate":
                return GLib.Variant("d", 1.0)
            elif property_name == "Shuffle":
                return GLib.Variant("b", False)
            elif property_name == "Metadata":
                return self._get_metadata_variant()
            elif property_name == "Volume":
                return GLib.Variant("d", self.app_window.vol_scale.get_value() / 100.0)
            elif property_name == "Position":
                return GLib.Variant("x", 0)
            elif property_name == "MinimumRate":
                return GLib.Variant("d", 1.0)
            elif property_name == "MaximumRate":
                return GLib.Variant("d", 1.0)
            elif property_name == "CanGoNext":
                return GLib.Variant("b", True)
            elif property_name == "CanGoPrevious":
                return GLib.Variant("b", True)
            elif property_name == "CanPlay":
                return GLib.Variant("b", True)
            elif property_name == "CanPause":
                return GLib.Variant("b", True)
            elif property_name == "CanSeek":
                return GLib.Variant("b", False)
            elif property_name == "CanControl":
                return GLib.Variant("b", True)
        
        return None

    def _handle_set_property(self, connection, sender, object_path, interface_name, property_name, value):
        if interface_name == "org.mpris.MediaPlayer2.Player":
            if property_name == "Volume":
                GLib.idle_add(self.app_window.vol_scale.set_value, value.get_double() * 100.0)
                return True
        return False

    def _get_metadata_variant(self):
        metadata = {}
        if self.app_window.current_station_data:
            # Track ID must be a valid D-Bus object path
            metadata["mpris:trackid"] = GLib.Variant("o", "/com/example/CyberRadio/track/0")
            
            title = self.app_window.track_label.get_label()
            station = self.app_window.station_label.get_label()
            
            metadata["xesam:title"] = GLib.Variant("s", title)
            metadata["xesam:album"] = GLib.Variant("s", station)
            
            # Art URL
            # Note: MPRIS usually expects a file:// URL or a remote URL
            # If we have a remote art URL, we can pass it directly.
            # MainWindow doesn't explicitly store the current art URL in a clean variable easy to access, 
            # but we can try to extract it or wait until we add a proper state management for it.
            # For now, let's just use what we have.
            
        return GLib.Variant("a{sv}", metadata)

    def update_playback_status(self):
        if not hasattr(self, 'connection'): return
        
        status = "Stopped"
        if self.app_window.current_station_data:
            status = "Paused" if self.app_window.player.get_is_paused() else "Playing"
            
        self._emit_properties_changed(
            "org.mpris.MediaPlayer2.Player",
            {"PlaybackStatus": GLib.Variant("s", status)}
        )

    def update_metadata(self):
        if not hasattr(self, 'connection'): return
        
        self._emit_properties_changed(
            "org.mpris.MediaPlayer2.Player",
            {"Metadata": self._get_metadata_variant()}
        )

    def _emit_properties_changed(self, interface_name, changed_properties):
        if not hasattr(self, 'connection'): return
        
        variant = GLib.Variant("(sa{sv}as)", (
            interface_name,
            changed_properties,
            []
        ))
        
        self.connection.emit_signal(
            None,
            "/org/mpris/MediaPlayer2",
            "org.freedesktop.DBus.Properties",
            "PropertiesChanged",
            variant
        )
