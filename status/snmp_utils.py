from puresnmp.api.raw import get
import socket




def fetch_snmp(ip, oid, community='public', timeout=2):
    try:
        socket.setdefaulttimeout(timeout)
        result = get(ip, community, oid)

        # Unwrap SNMP types
        if hasattr(result, "value"):
            result = result.value

        if isinstance(result, bytes):
            return result.decode("utf-8")
        return str(result)
    except Exception as e:
        return f"Error: {e}"
