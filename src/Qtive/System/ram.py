import psutil  # type: ignore
import platform


def get_info_ram():
    try:
        memory = psutil.virtual_memory()

        total_ram_gb = memory.total / (1024**3)
        avalible_ram_gb = memory.available / (1024**3)
        used_ram_gb = memory.used / (1024**3)
        percentage_used = memory.percent

        return {
            "total_gb": round(total_ram_gb, 2),
            "avalible_gb": round(avalible_ram_gb, 2),
            "used_gb": round(used_ram_gb, 2),
            "percentage_used": percentage_used,
            "low_performance": percentage_used > 85,
        }

    except Exception:
        try:
            if platform.system() == "Linux":
                with open("/proc/meminfo", "r") as f:
                    meminfo = f.read()
                lines = meminfo.split("\n")
                total = 0
                available = 0

                for line in lines:
                    if "MemTotal:" in line:
                        total = int(line.split()[1]) / 1024
                    elif "MemAvailable:" in line:
                        available = int(line.split()[1]) / 1024

                if total > 0:
                    used = total - available
                    percentage = (used / total) * 100

                    return {
                        "total_gb": round(total / 1024, 2),
                        "avalible_gb": round(available / 1024, 2),
                        "used_gb": round(used / 1024, 2),
                        "percentage_used": round(percentage, 2),
                        "low_performance": percentage > 85,
                    }

        except Exception:
            pass

        return {
            "total_gb": 0,
            "avalible_gb": 0,
            "used_gb": 0,
            "percentage_used": 0,
            "low_performance": False,
        }
