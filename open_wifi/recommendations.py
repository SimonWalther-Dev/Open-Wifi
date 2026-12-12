from open_wifi.i18n import TEXT


def build_recommendations(ping, network, lang):
    """Turn measured values into cautious, actionable guidance."""
    text = TEXT[lang]
    results = []
    average = ping.get("avg_ms")
    loss = ping.get("loss_percent")
    jitter = ping.get("jitter_ms")
    signal = network.get("signal_percent")

    if ping.get("status") == "invalid_host":
        results.append(text["invalid_host"])
    elif ping.get("status") == "dns_error":
        results.append(text["dns_error"])
    elif ping.get("status") == "ping_unavailable":
        results.append(text["ping_unavailable"])
    elif average is None:
        results.append(text["no_reply"])
        results.append(text["icmp_note"])
    elif average < 30:
        results.append(text["excellent"])
    elif average < 80:
        results.append(text["good"])
    elif average < 150:
        results.append(text["elevated"])
    else:
        results.append(text["very_high"])
        results.append(text["latency_steps"])

    if loss is not None and ping.get("status") == "ok":
        if loss >= 5:
            results.append(text["loss_severe"])
            results.append(text["loss_steps"])
        elif loss > 0:
            results.append(text["loss_some"])
        else:
            results.append(text["loss_none"])

    if jitter is not None and jitter > 20:
        results.append(text["jitter_high"])
    elif jitter is not None:
        results.append(text["jitter_ok"])

    if signal is not None:
        if signal < 50:
            results.append(text["weak"])
        else:
            results.append(text["strong"])
    else:
        results.append(text["no_wifi"])

    results.append(text["limitations"])
    return results
