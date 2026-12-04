#!/usr/bin/env python3
"""SOURCE BUILD: Report network interfaces, MAC, link state, gateways and DNS as JSON."""
import argparse
import json
import os
import platform
import socket
import sys
from pathlib import Path


def decode_hex_ip(hex_str):
    """Convert a 32-bit hex string from /proc/net/route to IPv4 dot-decimal."""
    try:
        val = int(hex_str, 16)
        # /proc/net/route stores IPs in little-endian order
        return f"{val & 0xFF}.{(val >> 8) & 0xFF}.{(val >> 16) & 0xFF}.{(val >> 24) & 0xFF}"
    except (ValueError, TypeError):
        return None


def parse_proc_route(route_path):
    """Parse /proc/net/route for default gateway."""
    gateway = None
    errors = []
    if route_path and route_path.is_file():
        try:
            content = route_path.read_text(encoding="ascii", errors="replace")
            for line in content.splitlines()[1:]:
                parts = line.strip().split()
                if len(parts) >= 3:
                    dest = parts[1]
                    gw = parts[2]
                    if dest in ("00000000", "0"):
                        decoded = decode_hex_ip(gw)
                        if decoded and decoded != "0.0.0.0":
                            gateway = decoded
                            break
        except OSError as err:
            errors.append(f"proc_route: {err}")
    return gateway, errors


def parse_resolv_conf(resolv_path):
    """Parse /etc/resolv.conf for nameserver entries."""
    nameservers = []
    errors = []
    if resolv_path and resolv_path.is_file():
        try:
            content = resolv_path.read_text(encoding="utf-8", errors="replace")
            for line in content.splitlines():
                parts = line.strip().split()
                if len(parts) >= 2 and parts[0] == "nameserver":
                    nameservers.append(parts[1])
        except OSError as err:
            errors.append(f"resolv_conf: {err}")
    return nameservers, errors


def scan_sysfs_net(sysfs_net_path):
    """Scan /sys/class/net entries for interface metadata."""
    interfaces = []
    errors = []
    try:
        entries = sorted(sysfs_net_path.iterdir())
    except OSError as err:
        return [], [f"sysfs_net: {err}"]

    for iface_dir in entries:
        name = iface_dir.name
        is_wireless = (iface_dir / "wireless").is_dir() or name.startswith("wl")
        is_loopback = name == "lo"

        if is_loopback:
            iface_type = "loopback"
        elif is_wireless:
            iface_type = "wireless"
        else:
            iface_type = "ethernet"

        mac_address = "unknown"
        addr_file = iface_dir / "address"
        if addr_file.is_file():
            try:
                mac_address = addr_file.read_text(encoding="ascii").strip()
            except OSError:
                pass

        operstate = "unknown"
        oper_file = iface_dir / "operstate"
        if oper_file.is_file():
            try:
                operstate = oper_file.read_text(encoding="ascii").strip().lower()
            except OSError:
                pass

        mtu = None
        mtu_file = iface_dir / "mtu"
        if mtu_file.is_file():
            try:
                mtu = int(mtu_file.read_text(encoding="ascii").strip())
            except (ValueError, OSError):
                pass

        speed_mbps = None
        speed_file = iface_dir / "speed"
        if speed_file.is_file():
            try:
                val = int(speed_file.read_text(encoding="ascii").strip())
                if val >= 0:
                    speed_mbps = val
            except (ValueError, OSError):
                pass

        interfaces.append({
            "name": name,
            "type": iface_type,
            "mac_address": mac_address,
            "operstate": operstate,
            "mtu": mtu,
            "speed_mbps": speed_mbps,
        })

    return interfaces, errors


def scan_network(sysfs_net_path=None, proc_route_path=None, resolv_conf_path=None):
    errors = []
    hostname = socket.gethostname() or "unknown"
    net_data = {
        "status": "unknown",
        "hostname": hostname,
        "interfaces": [],
        "default_gateway": None,
        "dns_servers": [],
        "errors": errors,
    }

    used_sysfs = False
    if sysfs_net_path is not None and sysfs_net_path.is_dir():
        ifaces, s_errors = scan_sysfs_net(sysfs_net_path)
        net_data["interfaces"] = ifaces
        errors.extend(s_errors)
        used_sysfs = True
    elif sysfs_net_path is not None and not sysfs_net_path.exists():
        errors.append(f"sysfs_net not found: {sysfs_net_path}")

    if proc_route_path is not None and proc_route_path.is_file():
        gw, r_errors = parse_proc_route(proc_route_path)
        net_data["default_gateway"] = gw
        errors.extend(r_errors)
    elif proc_route_path is not None and not proc_route_path.exists():
        errors.append(f"proc_route not found: {proc_route_path}")

    if resolv_conf_path is not None and resolv_conf_path.is_file():
        dns, d_errors = parse_resolv_conf(resolv_conf_path)
        net_data["dns_servers"] = dns
        errors.extend(d_errors)
    elif resolv_conf_path is not None and not resolv_conf_path.exists():
        errors.append(f"resolv_conf not found: {resolv_conf_path}")

    # Fallback to host network resolution if no explicit sysfs_net was provided
    if not used_sysfs and not errors:
        primary_ipv4 = None
        try:
            primary_ipv4 = socket.gethostbyname(hostname)
        except OSError:
            pass

        ipv6_addrs = []
        try:
            for info in socket.getaddrinfo(hostname, None, type=socket.AF_INET6):
                ipv6_addrs.append(info[4][0])
        except OSError:
            pass

        net_data["interfaces"].append({
            "name": "primary",
            "type": "host_adapter",
            "ipv4": primary_ipv4,
            "ipv6": ipv6_addrs,
            "operstate": "up" if primary_ipv4 else "unknown",
        })

    if errors:
        net_data["status"] = "partial" if net_data["interfaces"] else "unreadable"
    else:
        net_data["status"] = "detected" if net_data["interfaces"] else "none"

    return net_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sysfs-net", type=Path, default=Path("/sys/class/net"), help="Path to /sys/class/net")
    parser.add_argument("--proc-route", type=Path, default=Path("/proc/net/route"), help="Path to /proc/net/route")
    parser.add_argument("--resolv-conf", type=Path, default=Path("/etc/resolv.conf"), help="Path to /etc/resolv.conf")
    args = parser.parse_args()

    explicit_args = " ".join(sys.argv)
    sysfs_net = args.sysfs_net if ("--sysfs-net" in explicit_args or args.sysfs_net.exists()) else None
    proc_route = args.proc_route if ("--proc-route" in explicit_args or args.proc_route.exists()) else None
    resolv_conf = args.resolv_conf if ("--resolv-conf" in explicit_args or args.resolv_conf.exists()) else None

    result = scan_network(sysfs_net, proc_route, resolv_conf)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
