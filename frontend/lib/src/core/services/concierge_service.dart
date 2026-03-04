import 'package:flutter/foundation.dart';
import 'dart:js_interop';
import 'dart:js_interop_unsafe';

/// Sends a prompt to the Academy Concierge iframe and ensures it is visible.
///
/// Works with the `hosi-widget-frame` iframe injected by the header.
/// If the iframe doesn't exist yet it is created with the canonical styles.
class ConciergeService {
  ConciergeService._();

  // Self-hosted concierge at /concierge/ — fixes CDN Tailwind warning,
  // missing index.css 404, and service worker noise.
  // WebSocket proxy for Gemini is handled by nginx /api-proxy/ location.
  static const String _url = '/concierge/';

  /// Open the Concierge and auto-submit [prompt].
  /// Safe to call on every course click — idempotent if iframe already open.
  static void setPrompt(String prompt) {
    if (!kIsWeb) return;

    // Escape single-quotes and newlines for safe JS string literal
    final safe = prompt
        .replaceAll('\\', '\\\\')
        .replaceAll("'", "\\'")
        .replaceAll('\n', ' ')
        .replaceAll('\r', '');

    final script = '''
(function() {
  var p = '$safe';
  var iframe = document.getElementById('hosi-widget-frame');
  if (!iframe) {
    iframe = document.createElement('iframe');
    iframe.id = 'hosi-widget-frame';
    iframe.src = '$_url';
    iframe.allow = 'microphone';
    iframe.style.cssText = [
      'position:fixed','top:0px','left:272px',
      'width:400px','height:calc(100vh - 20px)',
      'z-index:99999','background:transparent','overflow:hidden',
      'pointer-events:auto','transition:width 0.3s,height 0.3s',
      'border:none','border-radius:2.5rem','box-shadow:none'
    ].join(';');
    document.body.appendChild(iframe);
    iframe.addEventListener('load', function() {
      setTimeout(function() {
        try { iframe.contentWindow.postMessage({type:'user-prompt',text:p}, '*'); } catch(e) {}
      }, 900);
    });
  } else {
    iframe.style.display = 'block';
    if (iframe.contentWindow) {
      try { iframe.contentWindow.postMessage({type:'user-prompt',text:p}, '*'); } catch(e) {}
    }
  }
})();
''';
    globalContext.callMethod('eval'.toJS, script.toJS);
  }
}
