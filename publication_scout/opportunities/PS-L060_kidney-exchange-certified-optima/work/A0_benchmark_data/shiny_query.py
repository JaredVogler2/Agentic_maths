#!/usr/bin/env python3
"""Query the public Shiny results app (optimalmatching.com/kep-survey-2025) over its websocket, the same way a
browser does, for one selection of inputs; prints the plotly heatmap data (z, text) returned for distPlot/otherPlot.
Usage: shiny_query.py SIZE NDD K CHAIN(cycle_len|cycle_len+1|2*cycle_len) WEIGHTED(1|0) REPORT(opt|lpval|...)"""
import json, sys, ssl, os, random, string, websocket
size, ndd, K, ch, wt, rep = sys.argv[1:7]
url = "wss://www.optimalmatching.com/kep-survey-2025/websocket/"
px = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
from urllib.parse import urlparse
p = urlparse(px)
ws = websocket.create_connection(url, http_proxy_host=p.hostname, http_proxy_port=p.port, proxy_type="http",
                                 sslopt={"ca_certs": "/root/.ccr/ca-bundle.crt"}, timeout=60)
inputs = {"sizes:shiny.checkbox": None, "sizes": [size], "ndd": [ndd], "cycle_lens": [K], "chain_lens": [ch],
          "weighted": [wt], "all": False, "report": rep,
          "cycle_models": ["CF", "HCF", "EF2-CG", "EEF", "PIEF"],
          "chain_models": ["CF-CHAIN", "HCF-CHAIN", "EF-CHAIN-STANDARD-CG", "EF-CHAIN-MTZ", "EEF-CHAIN-STANDARD-CG", "EEF-CHAIN-MTZ", "PIEF-CHAIN"],
          "hybrid": True, "variants": ["BNP-DFS", "BNP-PICEF", "CG-TSP", "JL-BNP", "JL-BNP-PICEF", "DCD", "BPMDD"],
          "palette": "Blue-Red", ".clientdata_output_distPlot_width": 1000, ".clientdata_output_distPlot_height": 400,
          ".clientdata_output_otherPlot_width": 1000, ".clientdata_output_otherPlot_height": 400,
          ".clientdata_output_hybridPlot_width": 1000, ".clientdata_output_hybridPlot_height": 400,
          ".clientdata_output_rcvfPlot_width": 1000, ".clientdata_output_rcvfPlot_height": 400,
          ".clientdata_output_distPlot_hidden": False, ".clientdata_output_otherPlot_hidden": False,
          ".clientdata_output_hybridPlot_hidden": False, ".clientdata_output_rcvfPlot_hidden": False,
          ".clientdata_pixelratio": 1, ".clientdata_url_protocol": "https:", ".clientdata_url_hostname": "www.optimalmatching.com",
          ".clientdata_url_port": "", ".clientdata_url_pathname": "/kep-survey-2025/", ".clientdata_url_search": "",
          ".clientdata_url_hash_initial": "", ".clientdata_url_hash": "", ".clientdata_singletons": "",
          ".clientdata_allowDataUriScheme": True}
del inputs["sizes:shiny.checkbox"]
ws.send(json.dumps({"method": "init", "data": inputs}))
got = {}
for _ in range(60):
    try:
        m = ws.recv()
    except Exception as e:
        print("recv end", e, file=sys.stderr); break
    try:
        j = json.loads(m)
    except Exception:
        continue
    vals = j.get("values") or {}
    for k, v in vals.items():
        got[k] = v
    if all(k in got for k in ("distPlot", "otherPlot")):
        break
ws.close()
print(json.dumps(got))
