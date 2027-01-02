# Probelauf

## Selbsttests vor den Lint-Regeln (Schritt 2.1, 2027-01-02)

Aufruf: `python -m unittest discover -s scripts/tests -p "test_lint_skills.py"` am Stand nach Phase 1, mit den neuen
Tests und ohne die neuen Regeln. Gekürzt auf die Befund- und die Schlusszeilen; die übrigen Tests waren grün.

```
FAIL: test_entry_without_docs_folder_reports_the_missing_page (test_lint_skills.GuideTests.test_entry_without_docs_folder_reports_the_missing_page)
FAIL: test_example_links_do_not_count (test_lint_skills.GuideTests.test_example_links_do_not_count) (example='`[b.md](docs/b.md)`')
FAIL: test_example_links_do_not_count (test_lint_skills.GuideTests.test_example_links_do_not_count) (example='```\n[b.md](docs/b.md)\n```')
FAIL: test_link_to_missing_page_is_error (test_lint_skills.GuideTests.test_link_to_missing_page_is_error)
FAIL: test_page_without_link_from_the_entry_is_error (test_lint_skills.GuideTests.test_page_without_link_from_the_entry_is_error)
FAIL: test_pages_without_entry_are_one_error (test_lint_skills.GuideTests.test_pages_without_entry_are_one_error)
FAIL: test_size_limit_counts_bytes_without_carriage_returns (test_lint_skills.GuideTests.test_size_limit_counts_bytes_without_carriage_returns) (extra=1, crlf=False)
FAIL: test_size_limit_counts_bytes_without_carriage_returns (test_lint_skills.GuideTests.test_size_limit_counts_bytes_without_carriage_returns) (extra=1, crlf=True)
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='./docs/a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='docs/a.md#anker')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='../README.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Einstieg', target='docs/a.md "Titel"')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='docs/a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='./a.md')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='a.md#anker')
FAIL: test_wrong_link_form_is_error (test_lint_skills.GuideTests.test_wrong_link_form_is_error) (source='Seite', target='../CLAUDE.md')

Ran 96 tests in 11.168s

FAILED (failures=17)
```
