"""Void elements must not hide a raw delimiter after a skipped region."""

import os
import unittest

from tools.visual_check import maths_hits

_FOLLOWING = "<p>See \\(x\\).</p>"


def _then_visible(inner: str) -> str:
    return f"{inner}{_FOLLOWING}"


class MathsHitsTests(unittest.TestCase):
    def test_bare_void_elements_inside_code_flag_the_following_delimiter(self) -> None:
        for tag in ("<br>", "<wbr>", '<img src="x">'):
            with self.subTest(tag=tag):
                html = _then_visible(f"<code>\\(hidden\\){tag}</code>")
                self.assertEqual(maths_hits(html), ["\\("])

    def test_self_closed_void_elements_inside_code_flag_the_following_delimiter(self) -> None:
        for tag in ("<br/>", "<wbr/>", '<img src="x"/>'):
            with self.subTest(tag=tag):
                html = _then_visible(f"<code>\\(hidden\\){tag}</code>")
                self.assertEqual(maths_hits(html), ["\\("])

    def test_paired_span_inside_code_flags_the_following_delimiter(self) -> None:
        html = _then_visible("<code>\\(hidden\\)<span>note</span></code>")
        self.assertEqual(maths_hits(html), ["\\("])

    def test_skip_region_with_no_void_child_flags_the_following_delimiter(self) -> None:
        html = _then_visible("<code>\\(hidden\\)</code>")
        self.assertEqual(maths_hits(html), ["\\("])

    def test_bare_void_tag_outside_a_skip_region_flags_the_following_delimiter(self) -> None:
        html = _then_visible("<p>Line<br>break</p>")
        self.assertEqual(maths_hits(html), ["\\("])

    def test_delimiters_only_inside_skipped_regions_are_ignored(self) -> None:
        samples = (
            "<code>\\(x\\)</code>",
            "<pre>\\(x\\)</pre>",
            '<span class="katex">\\(x\\)</span>',
            '<span class="math">\\(x\\)</span>',
            "<annotation>\\(x\\)</annotation>",
            "<script>\\(x\\)</script>",
            "<style>\\(x\\)</style>",
        )
        for html in samples:
            with self.subTest(html=html):
                self.assertEqual(maths_hits(html), [])

    def test_katex_class_does_not_hide_the_following_delimiter(self) -> None:
        html = _then_visible('<span class="katex">\\(hidden\\)</span>')
        self.assertEqual(maths_hits(html), ["\\("])

    def test_code_and_pre_do_not_hide_the_following_delimiter(self) -> None:
        html = _then_visible("<code>\\(hidden\\)</code><pre>\\(also\\)</pre>")
        self.assertEqual(maths_hits(html), ["\\("])

    def test_stray_end_br_inside_code_does_not_pop_the_parent(self) -> None:
        html = _then_visible("<code><br></br>\\(hidden\\)</code>")
        self.assertEqual(maths_hits(html), ["\\("])


class VisualCheckAuditTests(unittest.TestCase):
    def test_katex_error_count_detects_error_spans(self) -> None:
        from tools.visual_check import katex_error_count

        self.assertEqual(katex_error_count('<span class="katex">x</span>'), 0)
        self.assertEqual(
            katex_error_count(
                '<span class="katex-error">bad1</span><span class="foo katex-error">bad2</span>'
            ),
            2,
        )

    def test_scan_site_and_dead_internal_links(self) -> None:
        import tempfile
        from pathlib import Path
        from tools.visual_check import dead_internal_links, scan_site, write_report

        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "_site"
            (site / "articles").mkdir(parents=True)
            (site / "labs").mkdir(parents=True)
            (site / "index.html").write_text(
                '<a href="articles/ok.html">ok</a>'
                '<a href="/labs/">labs</a>'
                '<a href="https://example.com/offsite">ext</a>'
                '<a href="mailto:test@example.com">mail</a>'
                '<a href="#top">anchor</a>'
                '<a href="articles/missing.html?x=1#sec">dead</a>',
                encoding="utf-8",
            )
            (site / "articles" / "ok.html").write_text(
                '<p>Clean page</p><a href="../index.html">home</a>',
                encoding="utf-8",
            )
            (site / "articles" / "broken.html").write_text(
                '<p><span class="katex-error">\badcmd</span></p>',
                encoding="utf-8",
            )
            (site / "labs" / "index.html").write_text("<p>Labs</p>", encoding="utf-8")

            total, bad, captions = scan_site(site)
            self.assertEqual(total, 4)
            self.assertEqual(captions, [])
            self.assertEqual(bad, [("articles/broken.html", ".katex-error (x1)")])

            dead = dead_internal_links(site)
            self.assertEqual(dead, [("index.html", "articles/missing.html?x=1#sec")])

            report = Path(tmp) / "report.md"
            write_report(report, total, bad, captions, dead, ["index.html (390px dark): horizontal overflow of 12px"], False)
            text = report.read_text(encoding="utf-8")
            self.assertIn("Post-publish visual check: FAILED", text)
            self.assertIn("articles/broken.html", text)
            self.assertIn("articles/missing.html?x=1#sec", text)
            self.assertIn("390px dark", text)

    def test_visual_check_workflow_matches_publish_name(self) -> None:
        from pathlib import Path

        root = Path(__file__).resolve().parent
        publish = (root / ".github/workflows/publish.yml").read_text(encoding="utf-8")
        visual = (root / ".github/workflows/visual-check.yml").read_text(encoding="utf-8")
        self.assertIn("name: Build and publish", publish)
        self.assertIn('workflows: ["Build and publish"]', visual)
        self.assertIn("actions: read", visual)
        self.assertIn("tools/visual_check.py", visual)


class GeneratedCaptionTests(unittest.TestCase):
    def test_caption_tex_is_separate_and_visible_tex_is_not_hidden(self):
        from tools.visual_check import maths_findings
        html = r'<table><caption class="extra a11y-caption">Dose \log_{10} x</caption></table><p>\(visible\)</p>'
        visible, captions = maths_findings(html)
        self.assertEqual(visible, [r'\('])
        self.assertEqual(captions, [r'Dose \log_{10} x'])

    def test_only_exact_generated_caption_marker_changes_category(self):
        from tools.visual_check import maths_findings
        for opening, closing in (
            ('<caption>', '</caption>'),
            ('<caption class="a11y-caption-other">', '</caption>'),
            ('<div class="a11y-caption">', '</div>'),
        ):
            with self.subTest(opening=opening):
                self.assertEqual(maths_findings(opening + r'\(visible\)' + closing), ([r'\('], []))

    def test_nested_and_void_caption_tags_do_not_capture_following_prose(self):
        from tools.visual_check import maths_findings
        for br in ('<br>', '<br/>', '<br></br>'):
            with self.subTest(br=br):
                html = r'<caption class="a11y-caption"><span>\alpha_{i}</span>' + br + r'</caption><p>\(visible\)</p>'
                self.assertEqual(maths_findings(html), ([r'\('], [r'\alpha_{i}']))

    def test_plain_captions_and_rendered_math_are_clean(self):
        from tools.visual_check import maths_findings
        html = (r'<caption class="a11y-caption">Dose and response '
                r'<span class="katex"><annotation>\log_{10}</annotation></span></caption>'
                r'<span class="math"><span class="katex">\(rendered\)</span></span>')
        self.assertEqual(maths_findings(html), ([], []))

    def test_cli_report_and_exit_keep_each_category_failure_producing(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        script = Path(__file__).parent / 'tools/visual_check.py'
        caption = r'<table><caption class="a11y-caption">Dose \log_{10} x</caption></table>'
        visible = r'<p>\(visible\)</p>'
        katex = '<span class="katex-error">bad formula</span>'
        cases = (
            ('clean', '<table><caption class="a11y-caption">Dose and response</caption></table>', 0, 0),
            ('caption', caption, 0, 1),
            ('visible', visible, 1, 0),
            ('both', caption + visible, 1, 1),
            ('katex_and_caption', katex + caption, 1, 1),
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, html, visible_count, caption_count in cases:
                with self.subTest(name=name):
                    site = root / name
                    site.mkdir()
                    (site / 'index.html').write_text(html, encoding='utf-8')
                    report = root / (name + '.md')
                    result = subprocess.run([sys.executable, str(script), '--site', str(site),
                                             '--skip-browser', '--report', str(report)],
                                            capture_output=True, text=True)
                    failed = bool(visible_count or caption_count)
                    self.assertEqual(result.returncode, int(failed), result.stderr)
                    text = report.read_text()
                    self.assertIn('Post-publish visual check: ' + ('FAILED' if failed else 'PASSED'), text)
                    self.assertIn(f'**Visible maths / `.katex-error` (pages):** {visible_count}', text)
                    self.assertIn(f'**Raw TeX in generated captions / accessible names (pages):** {caption_count}', text)
                    self.assertIn(f'visible maths pages: {visible_count}', result.stdout)
                    self.assertIn(f'accessible-name pages with raw TeX: {caption_count}', result.stdout)
                    if caption_count:
                        self.assertIn(r'Dose \log_{10} x', text)
                    if name == 'katex_and_caption':
                        self.assertIn('.katex-error (x1)', text)


def resolver_script():
    """Execute the workflow's exact resolver, not a second implementation."""
    import textwrap
    from pathlib import Path
    workflow = (Path(__file__).parent / '.github/workflows/visual-check.yml').read_text()
    return textwrap.dedent(workflow.split('          script: |\n', 1)[1].split('\n      - ', 1)[0])


class PublishResolverTests(unittest.TestCase):
    def resolve(self, **case):
        import json
        import subprocess
        harness = r"""
const spec = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const outputs = {}, calls = [];
const repo = {full_name: 'ChrisWnuczynski/stat-wiki'};
const run = {id: 682, workflow_id: 42, path: '.github/workflows/publish.yml',
  repository: repo, head_repository: repo, head_branch: 'main', status: 'completed',
  conclusion: 'success', event: 'push', head_sha: 'a'.repeat(40), ...spec.run};
const artifact = {id: 123, name: 'github-pages', expired: false,
  expires_at: '2999-01-01T00:00:00Z', size_in_bytes: 10,
  workflow_run: {id: 682, head_sha: run.head_sha}, ...spec.artifact};
const actions = {
  getWorkflow: async args => {
    calls.push(['workflow', args]);
    return {data: {id: 42, path: '.github/workflows/publish.yml', ...spec.workflow}};
  },
  getWorkflowRun: async args => {
    calls.push(['run', args]);
    if (spec.apiError) throw Object.assign(new Error('API failure'), {status: spec.apiError === 'network' ? undefined : spec.apiError});
    return {data: {...run, id: args.run_id}};
  },
  listWorkflowRuns: 'runs', listWorkflowRunArtifacts: 'artifacts',
};
const paginate = async (method, args) => {
  calls.push(['artifacts', args]);
  if (spec.noArtifacts || (spec.older && args.run_id !== 682)) return [];
  return spec.duplicate ? [artifact, artifact] : [artifact];
};
paginate.iterator = async function* (method, args) {
  calls.push(['list', args]);
  if (spec.older) yield {data: {workflow_runs: [{id: 683}]}};
  yield {data: {workflow_runs: spec.empty ? [] : [{id: 682}]}};
};
const github = {rest: {actions}, paginate};
const context = {repo: {owner: 'ChrisWnuczynski', repo: 'stat-wiki'},
  eventName: spec.event || 'workflow_dispatch', payload: {workflow_run: {id: 682, head_sha: 'untrusted'}}};
const core = {setOutput: (k, v) => {outputs[k] = v;}, info: () => {}};
process.env.INPUT_RUN_ID = spec.input === undefined ? '682' : spec.input;
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
(async () => {
  try { await new AsyncFunction('github', 'context', 'core', spec.script)(github, context, core);
    console.log(JSON.stringify({outputs, calls}));
  } catch (error) { console.log(JSON.stringify({error: error.message, outputs, calls})); }
})();
"""
        result = subprocess.run(['node', '-e', harness],
                                input=json.dumps(dict(case, script=resolver_script())),
                                text=True, capture_output=True, check=True)
        return json.loads(result.stdout)

    def test_explicit_and_triggered_runs_validate_before_outputs(self):
        for event in ('workflow_dispatch', 'workflow_run'):
            for publish_event in ('push', 'workflow_dispatch'):
                with self.subTest(event=event, publish_event=publish_event):
                    result = self.resolve(event=event, run={'event': publish_event})
                    self.assertNotIn('error', result)
                    self.assertEqual(result['outputs'],
                                     {'run_id': '682', 'site_sha': 'a'*40, 'artifact_id': '123'})
                    self.assertEqual([call[0] for call in result['calls']], ['workflow', 'run', 'artifacts'])

    def test_rejects_malformed_explicit_ids_before_fetching_run(self):
        for value in ('0', '-1', '1.5', '1e3', '682; exit 0', '9007199254740992', 'NaN'):
            with self.subTest(value=value):
                result = self.resolve(input=value)
                self.assertIn('positive safe integer', result['error'])
                self.assertEqual(result['outputs'], {})
                self.assertEqual([call[0] for call in result['calls']], ['workflow'])

    def test_rejects_untrusted_or_unsuccessful_run_before_artifact_lookup(self):
        invalid = (
            {'workflow_id': 7}, {'path': '.github/workflows/unrelated.yml'},
            {'repository': {'full_name': 'fixture/other'}},
            {'head_repository': {'full_name': 'fixture/other'}}, {'head_repository': None},
            {'head_branch': 'topic'}, {'status': 'in_progress'}, {'conclusion': 'failure'},
            {'conclusion': 'cancelled'}, {'event': 'pull_request'}, {'event': 'schedule'},
            {'head_sha': 'main'}, {'head_sha': None},
        )
        for event in ('workflow_dispatch', 'workflow_run'):
            for run in invalid:
                with self.subTest(event=event, run=run):
                    result = self.resolve(event=event, run=run)
                    self.assertIn('same-repository main publish', result['error'])
                    self.assertEqual(result['outputs'], {})
                    self.assertNotIn('artifacts', [call[0] for call in result['calls']])

    def test_rejects_missing_expired_wrong_or_ambiguous_artifacts(self):
        cases = [dict(noArtifacts=True), dict(duplicate=True)]
        cases += [dict(artifact=value) for value in (
            {'name': 'unrelated'}, {'expired': True}, {'expires_at': '2000-01-01T00:00:00Z'},
            {'expires_at': 'invalid'}, {'size_in_bytes': 0}, {'id': -1},
            {'workflow_run': {'id': 681, 'head_sha': 'a'*40}},
            {'workflow_run': {'id': 682, 'head_sha': 'b'*40}},
        )]
        for case in cases:
            with self.subTest(case=case):
                result = self.resolve(**case)
                self.assertIn('available github-pages artifact', result['error'])
                self.assertEqual(result['outputs'], {})

    def test_automatic_replay_paginates_past_unavailable_artifacts(self):
        result = self.resolve(input='', older=True)
        self.assertNotIn('error', result)
        self.assertEqual(result['outputs']['run_id'], '682')
        self.assertEqual([args['run_id'] for name, args in result['calls'] if name == 'run'], [683, 682])
        args = next(args for name, args in result['calls'] if name == 'list')
        self.assertEqual((args['workflow_id'], args['branch'], args['status']), (42, 'main', 'success'))

    def test_no_match_and_api_errors_fail_closed(self):
        for case in (dict(empty=True), dict(apiError=403), dict(apiError=500), dict(apiError='network'),
                     dict(noArtifacts=True), dict(run={'event': 'pull_request'})):
            with self.subTest(case=case):
                result = self.resolve(input='', **case)
                self.assertIn('error', result)
                self.assertEqual(result['outputs'], {})
        for error in (403, 500, 'network'):
            self.assertIn('API failure', self.resolve(input='', apiError=error)['error'])

    def test_wrong_workflow_and_unsupported_trigger_fail_closed(self):
        for case in (dict(workflow={'path': '.github/workflows/other.yml'}), dict(event='pull_request')):
            self.assertIn('error', self.resolve(**case))

    def test_checker_revision_and_artifact_are_separate(self):
        from pathlib import Path
        workflow = (Path(__file__).parent / '.github/workflows/visual-check.yml').read_text()
        self.assertIn('ref: ${{ github.workflow_sha }}', workflow)
        self.assertNotIn('ref: ${{ steps.resolve.outputs.', workflow)
        self.assertIn('artifact-ids: ${{ steps.resolve.outputs.artifact_id }}', workflow)
        self.assertIn('merge-multiple: true', workflow)
        self.assertIn('run-id: ${{ steps.resolve.outputs.run_id }}', workflow)
        self.assertLess(workflow.index('id: resolve'), workflow.index('uses: actions/checkout'))


# Opt in where Chromium is installed; ordinary static unit tests need no browser.
# STATWIKI_VISUAL_BROWSER_TESTS=1 python -m unittest test_visual_check -v
@unittest.skipUnless(os.environ.get('STATWIKI_VISUAL_BROWSER_TESTS') == '1',
                     'set STATWIKI_VISUAL_BROWSER_TESTS=1 to run Chromium fixtures')
class VisualBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def check_fixture(self, theme='switch', body=''):
        import tempfile
        from pathlib import Path
        from tools.visual_check import viewport_mode_checks
        script = "document.body.className = localStorage.getItem('quarto-color-scheme') === 'alternate' ? 'quarto-dark' : 'quarto-light';"
        if theme != 'switch':
            script = f'document.body.className = {theme!r};'
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / 'index.html').write_text(
                '<!doctype html><style>body{margin:0}body.quarto-dark{background:#111;color:#eee}</style>'
                f'<body>{body}<script>{script}</script></body>', encoding='utf-8')
            return viewport_mode_checks(self.browser, site, None)

    def test_clipped_caption_and_visible_error_remain_distinct(self):
        from tools.visual_check import maths_findings, katex_error_count
        page = self.browser.new_page()
        try:
            page.set_content(r"""<style>caption.a11y-caption {
                position:absolute; width:1px; height:1px; padding:0; margin:-1px;
                overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0;
                }</style><table><caption class="a11y-caption">Dose \log_{10} x</caption>
                <tr><td>1</td></tr></table><p>\(visible\)</p>
                <span class="katex-error">bad formula</span>""")
            metrics = page.locator('caption').evaluate("""el => ({
                width: el.getBoundingClientRect().width,
                height: el.getBoundingClientRect().height,
                clip: getComputedStyle(el).clip})""")
            self.assertEqual(metrics, {'width': 1, 'height': 1, 'clip': 'rect(0px, 0px, 0px, 0px)'})
            self.assertEqual(maths_findings(page.content()), ([r'\('], [r'Dose \log_{10} x']))
            self.assertEqual(katex_error_count(page.content()), 1)
            session = page.context.new_cdp_session(page)
            try:
                tree = session.send('Accessibility.getFullAXTree')['nodes']
                self.assertTrue(any(node.get('role', {}).get('value') == 'table' and
                                    node.get('name', {}).get('value') == r'Dose \log_{10} x' and
                                    not node.get('ignored') for node in tree))
            finally:
                session.detach()
        finally:
            page.close()

    def test_both_themes_pass_all_four_widths(self):
        self.assertEqual(self.check_fixture(), [])

    def test_always_light_fails_every_dark_width(self):
        problems = self.check_fixture('quarto-light')
        self.assertEqual(len(problems), 4)
        for width in (390, 1024, 1280, 1920):
            self.assertTrue(any(f'{width}px dark): requested dark theme did not load' in p for p in problems))

    def test_always_dark_fails_every_light_width(self):
        problems = self.check_fixture('quarto-dark')
        self.assertEqual(len(problems), 4)
        self.assertTrue(all('light): requested light theme did not load' in p for p in problems))

    def test_missing_or_contradictory_theme_fails_both_modes(self):
        for theme in ('', 'quarto-light quarto-dark'):
            with self.subTest(theme=theme):
                self.assertEqual(len(self.check_fixture(theme)), 8)

    def test_overflow_and_katex_errors_still_fail_all_eight_combinations(self):
        problems = self.check_fixture(body='<div style="width:2500px">wide</div><span class="katex-error">bad</span>')
        self.assertEqual(len(problems), 16)
        for width in (390, 1024, 1280, 1920):
            for mode in ('light', 'dark'):
                prefix = f'index.html ({width}px {mode}):'
                hits = [p for p in problems if p.startswith(prefix)]
                self.assertEqual(len(hits), 2)
                self.assertTrue(any('horizontal overflow' in p for p in hits))
                self.assertTrue(any('.katex-error' in p for p in hits))

    def test_cold_history_preserves_body_scroll_with_delayed_quarto_header_offset(self):
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        from pathlib import Path
        import tempfile
        from threading import Thread
        import build_wiki

        root = Path(__file__).resolve().parent
        site_css = (root / 'styles.css').read_text(encoding='utf-8')

        class QuietHandler(SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        # Reproduce Quarto's 64px static body padding vs 62px fixed-header ResizeObserver
        # macrotask plus zenscroll's auto -> manual scrollRestoration switch.
        fixture_template = """<!doctype html><html><head><style>
        body.nav-fixed {{ margin: 0; padding-top: 64px; }}
        header.fixed-top {{ position: fixed; top: 0; left: 0; right: 0; height: 62px; }}
        .quarto-container {{ display: grid; grid-template-columns: 280px 1fr; }}
        .sidebar {{ position: sticky; overflow-y: auto; max-height: 100vh; }}
        {site_css}
        </style>
        <script>
        document.addEventListener("DOMContentLoaded", function () {{
          const headerEl = document.querySelector("header.fixed-top");
          const observer = new ResizeObserver(() => {{
            setTimeout(() => {{
              const top = headerEl.clientHeight;
              document.body.setAttribute("data-bs-offset", top);
              document.body.style.paddingTop = top + "px";
              document.querySelectorAll(".sidebar").forEach(sb => {{
                sb.style.top = top + "px";
                sb.style.maxHeight = "calc(100vh - " + top + "px)";
              }});
            }}, 0);
          }});
          observer.observe(headerEl);
        }});
        </script></head>
        <body class="nav-sidebar docked nav-fixed">
        <header id="quarto-header" class="headroom fixed-top"></header>
        <div id="quarto-content" class="quarto-container">
          <nav id="quarto-sidebar" class="sidebar docked">
            <div class="sidebar-menu-container"><ul data-hydrated="true">
              {sidebar_items}
            </ul></div>
          </nav>
          <main style="height: 2600px;"><h1 id="title">{title}</h1></main>
        </div>
        {sidebar_js}
        <script>
        history.scrollRestoration = "auto";
        window.addEventListener("load", function () {{
          setTimeout(function () {{ history.scrollRestoration = "manual"; }}, 9);
        }});
        </script>
        </body></html>"""

        items = "\n".join(
            f'<li class="sidebar-item"><div class="sidebar-item-container">'
            f'<a class="sidebar-link" href="/p{(i % 2) + 1}.html">Item {i}</a></div></li>'
            for i in range(60)
        )
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            for idx in (1, 2):
                (site / f'p{idx}.html').write_text(
                    fixture_template.format(
                        site_css=site_css,
                        sidebar_items=items,
                        title=f'Page {idx}',
                        sidebar_js=build_wiki.SIDEBAR_JS,
                    ),
                    encoding='utf-8',
                )
            with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(site))) as server:
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                base = f'http://127.0.0.1:{server.server_port}'
                context = self.browser.new_context(viewport={'width': 1363, 'height': 936})
                try:
                    page = context.new_page()
                    page.goto(f'{base}/p1.html', wait_until='networkidle')
                    page.wait_for_timeout(150)
                    self.assertEqual(
                        page.locator('#quarto-sidebar').evaluate('el => getComputedStyle(el).overflowAnchor'),
                        'none',
                    )
                    page.locator('#quarto-sidebar a[href="/p2.html"]').first.click()
                    page.wait_for_url('**/p2.html')
                    page.wait_for_load_state('load')
                    page.wait_for_timeout(150)
                    page.mouse.move(900, 450)
                    page.mouse.wheel(0, 320)
                    page.wait_for_timeout(150)
                    self.assertEqual(page.evaluate('window.scrollY'), 320)
                    page.locator('#quarto-sidebar a[href="/p1.html"]').nth(5).click()
                    page.wait_for_url('**/p1.html')
                    page.wait_for_load_state('load')
                    page.wait_for_timeout(150)
                    page.locator('#quarto-sidebar a[href="/p2.html"]').nth(8).click()
                    page.wait_for_url('**/p2.html')
                    page.wait_for_load_state('load')
                    page.wait_for_timeout(150)

                    for action, expected_y in (
                        ('back', 0),
                        ('back', 320),
                        ('back', 0),
                        ('forward', 320),
                        ('forward', 0),
                        ('forward', 0),
                    ):
                        (page.go_back if action == 'back' else page.go_forward)(wait_until='commit')
                        page.wait_for_load_state('load')
                        page.wait_for_timeout(200)
                        self.assertEqual(page.evaluate('window.scrollY'), expected_y)
                finally:
                    context.close()
                    server.shutdown()
                    thread.join()


class BaselineComparisonTests(unittest.TestCase):
    def test_finding_key_collapses_whitespace_and_compares_text_details_verbatim(self):
        from tools.visual_check import finding_key
        self.assertEqual(
            finding_key("captions", "articles/x.html", "Accuracy  ( )"),
            finding_key("captions", "articles/x.html", "Accuracy ( )"),
        )
        self.assertNotEqual(
            finding_key("maths", "articles/x.html", ".katex-error (x1)"),
            finding_key("maths", "articles/x.html", ".katex-error (x2)"),
        )
        self.assertNotEqual(
            finding_key("captions", "articles/x.html", "( )"),
            finding_key("captions", "articles/y.html", "( )"),
        )

    def test_finding_key_buckets_layout_measurements_and_preserves_identities(self):
        from tools.visual_check import finding_key, load_baseline, BASELINE_PATH

        # 1. Small vs large overflow/escape/width regressions produce different keys.
        self.assertNotEqual(
            finding_key("layout", "", "beta-distribution at 1024: table escapes the infobox by 2.1px"),
            finding_key("layout", "", "beta-distribution at 1024: table escapes the infobox by 200px"),
        )
        self.assertEqual(
            finding_key("layout", "", "beta-distribution at 1024: table escapes the infobox by 2.1px"),
            finding_key("layout", "", "beta-distribution at 1024: table escapes the infobox by 2.5px"),
        )
        self.assertNotEqual(
            finding_key("layout", "", "index.html (390px light): horizontal overflow of 2px"),
            finding_key("layout", "", "index.html (390px light): horizontal overflow of 200px"),
        )
        self.assertNotEqual(
            finding_key("layout", "", "beta-distribution at 1024: body column is 490px"),
            finding_key("layout", "", "beta-distribution at 1024: body column is 200px"),
        )

        # 2. Different viewport widths produce different keys.
        self.assertNotEqual(
            finding_key("layout", "", "beta-distribution at 1024: table escapes the infobox by 2.1px"),
            finding_key("layout", "", "beta-distribution at 390: table escapes the infobox by 2.1px"),
        )
        self.assertNotEqual(
            finding_key("layout", "", "index.html (1024px light): horizontal overflow of 20px"),
            finding_key("layout", "", "index.html (390px light): horizontal overflow of 20px"),
        )
        self.assertNotEqual(
            finding_key("layout", "", "sidebar history at 1363, BFCache=False: Forward to first Explorer: body history 320 -> 324"),
            finding_key("layout", "", "sidebar history at 1024, BFCache=False: Forward to first Explorer: body history 320 -> 324"),
        )

        # 3. Seeded STA-1595 scroll-race baseline entries match re-runs of the same race,
        # while distinct steps, opposite directions, or much larger jumps do not match.
        seeded = load_baseline(BASELINE_PATH)
        seeded_layout_keys = {
            finding_key(entry["check"], entry["page"], entry["detail"])
            for entry in seeded
            if entry["check"] == "layout"
        }
        self.assertEqual(len(seeded_layout_keys), 2)

        explorer_prefix = "sidebar history at 1363, BFCache=False: Forward to first Explorer: body history "
        sampling_prefix = "sidebar history at 1363, BFCache=False: Forward to second Sampling bias: body history "
        self.assertIn(finding_key("layout", "", explorer_prefix + "318 -> 323"), seeded_layout_keys)
        self.assertIn(finding_key("layout", "", sampling_prefix + "0 -> 97"), seeded_layout_keys)
        self.assertIn(finding_key("layout", "", sampling_prefix + "0 -> 64"), seeded_layout_keys)
        self.assertNotIn(finding_key("layout", "", explorer_prefix + "320 -> 520"), seeded_layout_keys)
        self.assertNotIn(finding_key("layout", "", sampling_prefix + "105 -> 0"), seeded_layout_keys)
        self.assertNotEqual(
            finding_key("layout", "", sampling_prefix + "0 -> 105"),
            finding_key("layout", "", explorer_prefix + "320 -> 324"),
        )

    def test_classify_splits_new_known_and_stale(self):
        from tools.visual_check import classify_findings
        entries = [
            {"check": "captions", "page": "articles/a.html", "detail": "Cutoff ( )", "note": ""},
            {"check": "maths", "page": "articles/b.html", "detail": "\\(", "note": ""},
        ]
        findings = [
            ("captions", "articles/a.html", "Cutoff ( )"),
            ("dead-links", "articles/c.html", "/missing.html"),
        ]
        new, known, stale = classify_findings(findings, entries, {"maths", "captions", "dead-links"})
        self.assertEqual(known, [("captions", "articles/a.html", "Cutoff ( )")])
        self.assertEqual(new, [("dead-links", "articles/c.html", "/missing.html")])
        self.assertEqual([entry["page"] for entry in stale], ["articles/b.html"])

    def test_stale_ignores_checks_that_did_not_run(self):
        from tools.visual_check import classify_findings
        entries = [
            {"check": "layout", "page": "", "detail": "sidebar history at 1: x", "note": ""},
        ]
        new, known, stale = classify_findings([], entries, {"maths", "captions", "dead-links"})
        self.assertEqual((new, known, stale), ([], [], []))
        new, known, stale = classify_findings([], entries, {"layout"})
        self.assertEqual(len(stale), 1)

    def test_baseline_round_trip_preserves_notes(self):
        import tempfile
        from pathlib import Path
        from tools.visual_check import load_baseline, write_baseline
        previous = [
            {"check": "captions", "page": "articles/a.html", "detail": "Cutoff ( )", "note": "STA-1"},
        ]
        findings = [
            ("captions", "articles/a.html", "Cutoff ( )"),
            ("layout", "", "sidebar history at 1: x"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "baseline.json"
            write_baseline(path, findings, previous)
            entries = load_baseline(path)
        by_check = {entry["check"]: entry for entry in entries}
        self.assertEqual(by_check["captions"]["note"], "STA-1")
        self.assertEqual(by_check["layout"]["detail"], "sidebar history at 1: x")

    def test_cli_update_baseline_then_known_passes_and_new_fails(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        script = Path(__file__).parent / 'tools/visual_check.py'
        caption = r'<table><caption class="a11y-caption">Dose \log_{10} x</caption></table>'
        changed = r'<table><caption class="a11y-caption">Dose \log_{10} y</caption></table>'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / 'site'
            site.mkdir()
            page = site / 'index.html'
            page.write_text(caption, encoding='utf-8')
            baseline = root / 'baseline.json'
            report = root / 'report.md'

            def run(*extra):
                return subprocess.run(
                    [sys.executable, str(script), '--site', str(site), '--skip-browser',
                     '--baseline', str(baseline), '--report', str(report), *extra],
                    capture_output=True, text=True)

            adopted = run('--update-baseline')
            self.assertEqual(adopted.returncode, 0, adopted.stderr)
            self.assertTrue(baseline.is_file())
            self.assertIn('baseline updated', adopted.stdout)

            rerun = run()
            self.assertEqual(rerun.returncode, 0, rerun.stderr)
            self.assertIn('known findings (in baseline): 1', rerun.stdout)
            text = report.read_text()
            self.assertIn('Post-publish visual check: PASSED', text)
            self.assertIn('**Known findings (in the baseline, not failing):** 1', text)

            page.write_text(changed, encoding='utf-8')
            failed = run()
            self.assertEqual(failed.returncode, 1, failed.stderr)
            self.assertIn('new findings: 1', failed.stdout)
            text = report.read_text()
            self.assertIn('Post-publish visual check: FAILED', text)
            self.assertIn('**New findings (not in the baseline):** 1', text)
            self.assertIn('**Stale baseline entries (no longer occurring):** 1', text)


if __name__ == "__main__":
    unittest.main()
