"""
Photopea Studio
A minimal Streamlit shell that embeds Photopea as a clean, distraction-free editor.

What it does:
  - Launches Photopea straight into the editor (skips the start screen with the
    storage list on the left and the file-type / other-apps row at the bottom).
  - Hides Streamlit's own header, menu and footer so nothing frames the canvas.
  - Stretches the editor to fill the whole browser window.
  - Adds a Full screen button (and F11 works as a fallback for true browser full screen).

What it does NOT do:
  - It cannot remove Photopea's ad column. Those ads come from Photopea's own
    cross-origin frame, and browsers block any outside page from touching it.
    Use your browser ad blocker, or Photopea Premium, for an ad-free editor.

Run:
    pip install streamlit
    streamlit run photopea_studio.py
"""

import json
import urllib.parse

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Photopea Studio",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Strip Streamlit's own chrome so only the editor shows ---
st.markdown(
    """
    <style>
      #MainMenu, header, footer {visibility: hidden; height: 0;}
      [data-testid="stHeader"],
      [data-testid="stToolbar"],
      [data-testid="stDecoration"],
      [data-testid="stStatusWidget"],
      [data-testid="stSidebar"] {display: none !important;}

      [data-testid="stAppViewContainer"] {padding: 0 !important;}
      [data-testid="stAppViewContainer"] .main .block-container,
      .block-container {padding: 0 !important; margin: 0 !important; max-width: 100% !important;}
      [data-testid="stVerticalBlock"] {gap: 0 !important;}

      /* The only iframe in the app body is the Photopea component: make it fill the window */
      [data-testid="stAppViewContainer"] iframe {
        height: 100vh !important;
        width: 100% !important;
        border: none !important;
        display: block;
      }

      html, body {margin: 0; padding: 0; overflow: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Photopea launch config: open the editor directly, no start screen ---
# Flip values here if you want to experiment (e.g. theme). Keeping it minimal
# is safest: trimming "menus" is known to also hide the right-side panels.
photopea_config = {"environment": {"intro": False}}
photopea_url = "https://www.photopea.com#" + urllib.parse.quote(json.dumps(photopea_config))

# --- Self-contained editor shell with a full screen button ---
component_html = f"""
<style>
  html, body {{ margin:0; padding:0; height:100%; background:#1f1f1f; overflow:hidden; }}
  #wrap   {{ position:relative; width:100%; height:100vh; }}
  #ppframe{{ position:absolute; inset:0; width:100%; height:100%; border:0; }}
  #fsbtn  {{
    position:absolute; top:10px; right:16px; z-index:10;
    background:rgba(20,20,20,.82); color:#eaeaea; border:1px solid #4a4a4a;
    border-radius:8px; padding:8px 13px; cursor:pointer;
    font:14px/1 system-ui, -apple-system, Segoe UI, sans-serif;
    backdrop-filter:blur(4px); -webkit-backdrop-filter:blur(4px);
    transition:background .15s ease;
  }}
  #fsbtn:hover {{ background:rgba(45,45,45,.96); }}
</style>

<div id="wrap">
  <button id="fsbtn" title="Toggle full screen. F11 gives full browser full screen.">⛶ Full screen</button>
  <iframe id="ppframe"
          src="{photopea_url}"
          allow="fullscreen; clipboard-read; clipboard-write"
          allowfullscreen></iframe>
</div>

<script>
  const wrap  = document.getElementById('wrap');
  const btn   = document.getElementById('fsbtn');
  const frame = document.getElementById('ppframe');

  // --- Dismiss the start screen by creating a blank canvas the moment Photopea is ready.
  // Photopea posts the string "done" to us when it has finished loading. We answer with a
  // script command (its postMessage scripting channel works across origins). Change the
  // numbers below for a different default canvas: width, height, DPI, name.
  let started = false;
  function startEditor() {{
    if (started) return;
    started = true;
    frame.contentWindow.postMessage('app.documents.add(1920, 1080, 72, "Untitled");', '*');
  }}
  window.addEventListener('message', function (e) {{
    if (typeof e.data === 'string' && e.data === 'done') startEditor();
  }});

  function isFs() {{ return document.fullscreenElement || document.webkitFullscreenElement; }}

  btn.addEventListener('click', function () {{
    if (!isFs()) {{
      const req = wrap.requestFullscreen || wrap.webkitRequestFullscreen;
      if (req) req.call(wrap);
    }} else {{
      const exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (exit) exit.call(document);
    }}
  }});

  document.addEventListener('fullscreenchange', function () {{
    btn.textContent = isFs() ? '⤢ Exit full screen' : '⛶ Full screen';
  }});
</script>
"""

# height is forced to full viewport by the CSS above; this value is just a fallback.
components.html(component_html, height=1000, scrolling=False)
