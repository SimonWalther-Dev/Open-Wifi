from open_wifi.i18n import TEXT


def build_recommendations(ping, network, lang):
    # A short ping test suggests causes; it cannot prove the root cause.
    text = TEXT[lang]
    results = []
    average = ping.get("avg_ms")
    loss = ping.get("loss_percent")
    signal = network.get("signal_percent")

    if average is None:
        results.append(text["failed"])
    elif average < 50:
        results.append(text["excellent"])
    elif average < 120:
        results.append(text["good"])
    elif average < 500:
        results.extend([text["high"], text["router"]])
    else:
        results.extend([text["very_high"], text["router"]])

    if loss is not None:
        results.append(text["loss_found"] if loss > 0 else text["loss_none"])

    if signal is not None:
        results.append(text["weak"] if signal < 50 else text["strong"])
    else:
        results.append(text["no_wifi"])
    return results
