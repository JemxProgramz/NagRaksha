def percent(value):
    return "unavailable" if value is None else f"{value:.2%}"


def format_vch(vch):
    if not vch.get("total"):
        return "unavailable (0 venomous examples)"
    return (f"{percent(vch['rate'])} ({vch['count']}/{vch['total']}), "
            f"95% CI [{percent(vch['ci_low'])}, {percent(vch['ci_high'])}]")
