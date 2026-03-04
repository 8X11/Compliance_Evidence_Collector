import json
import subprocess
from datetime import datetime
import os

def run_command(cmd):
    # Run command and return output
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return result.stdout.strip() if result.returncode == 0 else "Error"
    except Exception as e:
        return f"Command failed: {str(e)}"

def collect():
    try:
        # System information
        hostname = run_command("hostname")
        uptime = run_command("uptime -p")
        kernel_version = run_command("uname -r")
        
        # Package information
        package_count = run_command("dpkg -l | grep -c '^ii'")
        last_update = run_command("grep 'upgrade' /var/log/dpkg.log | tail -1 | cut -d' ' -f1-2")
        
        # Security information
        security_updates = run_command("apt list --upgradable 2>/dev/null | grep -c 'security'")
        
        # User information
        user_count = run_command("cat /etc/passwd | grep -c '/bin/bash'")
        
        # Service information
        running_services = run_command("systemctl list-units --type=service --state=running | grep -c 'loaded'")
        
        # Disk usage
        disk_usage = run_command("df -h / | tail -1 | awk '{print $5}'")
        
        # Memory usage
        memory_info = run_command("free -m | grep '^Mem:' | awk '{print $3\"/\"$2\" MB\"}'")
        
        # Network interfaces
        network_interfaces = run_command("ip link show | grep -c 'state UP'")
        
        # SSH configuration
        ssh_config = run_command("grep '^PermitRootLogin' /etc/ssh/sshd_config 2>/dev/null || echo 'Not found'")
        
        # Firewall status
        firewall_status = run_command("ufw status | head -1")
        
        evidence = {
            "collector_name": "debian_system",
            "evidence_type": "system_audit",
            "collection_timestamp": datetime.utcnow().isoformat(),
            "system_info": {
                "hostname": hostname,
                "uptime": uptime,
                "kernel_version": kernel_version,
                "os_type": "Debian Linux"
            },
            "package_management": {
                "installed_packages": package_count,
                "last_security_update": last_update
            },
            "security": {
                "available_security_updates": security_updates,
                "ssh_root_login": ssh_config,
                "firewall_status": firewall_status
            },
            "system_resources": {
                "disk_usage": disk_usage,
                "memory_usage": memory_info,
                "running_services": running_services
            },
            "user_management": {
                "active_users": user_count
            },
            "network": {
                "active_interfaces": network_interfaces
            },
            "compliance_checks": {
                "system_uptime": "PASS" if "up" in uptime.lower() else "FAIL",
                "package_management": "PASS" if package_count.isdigit() else "FAIL",
                "security_updates": "PASS" if security_updates == "0" else "REVIEW",
                "user_accounts": "PASS" if int(user_count) < 50 else "REVIEW",
                "disk_space": "PASS" if "%" in disk_usage and int(disk_usage.replace("%", "")) < 90 else "REVIEW"
            },
            "status": "success"
        }
        
        return evidence
        
    except Exception as e:
        return {
            "collector_name": "debian_system",
            "evidence_type": "system_audit",
            "collection_timestamp": datetime.utcnow().isoformat(),
            "error": str(e),
            "status": "failed"
        }
