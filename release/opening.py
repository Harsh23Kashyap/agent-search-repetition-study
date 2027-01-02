"""Put the verified result and case reader first in the published opening."""
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
start = html.index('          <h2 class="h-small">What the paper showed</h2>')
end = html.index('\n        </div>', start)
opening = html[start:end]
paper_end = opening.index('\n          <h2 class="h-small">In our setup')
paper = opening[opening.index('\n') + 1:paper_end]
action = '          <p><a class="action" href="#reader" id="open-reader">Open the case reader</a></p>'
assert opening.count(action) == 1 and opening.count('<p data-claim="C1"></p>') == 1
assert opening.count('<p data-claim="C4"></p>') == 1
revised = '''          <p class="opening-result">
            Near-duplicate queries were less common late in the 24,512 ten-query sessions:
            <strong><span data-claim-value="C1:2"></span> early and <span data-claim-value="C1:5"></span> late.</strong>
            The interval narrowly missed the study’s precision requirement.
          </p>
          <p><a class="action" href="#reader" id="open-reader">Inspect a saved session</a></p>
          <details>
            <summary>Compare with the paper’s pooled result</summary>
''' + paper + '''
            <p>We measured word overlap within sessions of a fixed length. The paper pooled session lengths and used labels for repetition.</p>
            <p data-claim="C1"></p>
            <p data-claim="C4"></p>
          </details>'''
page.write_text(html[:start] + revised + html[end:])
