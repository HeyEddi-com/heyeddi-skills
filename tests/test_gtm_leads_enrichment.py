"""heyeddi-gtm-leads: importing a list the user gives, and row checks on leads.csv."""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "heyeddi-gtm-leads"
TODAY = "2026-12-10"

importer = load_skill_script("heyeddi-gtm-leads", "import_list")
checker = load_skill_script("heyeddi-gtm-leads", "check_leads")
schema = load_skill_script("heyeddi-gtm-leads", "_leads_schema")


def write_csv(path: Path, header: list[str], rows: list[list[str]], delimiter: str = ",") -> Path:
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter=delimiter)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def lead(**values: str) -> dict:
    row = {column: "" for column in schema.COLUMNS}
    row.update({
        "full_name": "Ana Ruiz", "title": "VP Sales", "company": "Acme", "company_domain": "acme.com",
        "location": "Mexico City", "ring": "1-network", "signals": "", "signal_status": "", "source": "https://acme.com/team",
        "last_enriched_at": "2026-12-01", "customer_flag": "false", "do_not_contact": "false", "contact_complete": "false", "status": "new",
    })
    row.update(values)
    return row


def write_leads(path: Path, rows: list[dict], extra: list[str] | None = None) -> Path:
    columns = schema.COLUMNS + (extra or [])
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return path


def messages(result: dict, severity: str = "error") -> list[str]:
    return [f["message"] for f in result["findings"] if f["severity"] == severity]


# ---------- shared normalization ----------

def test_domains_come_from_websites_and_work_emails_only():
    assert schema.domain("https://www.Acme.com/about?x=1") == "acme.com"
    assert schema.domain("acme.io") == "acme.io"
    assert schema.domain("not a domain") == ""
    assert schema.domain_from_email("ana@sub.acme.com") == "sub.acme.com"
    assert schema.domain_from_email("ana@gmail.com") == ""


def test_person_key_prefers_a_profile_url_then_name_and_domain():
    assert schema.person_key({"linkedin_url": "https://linkedin.com/in/ana/", "full_name": "x", "company_domain": "y"}) == "url:linkedin.com/in/ana"
    assert schema.person_key({"full_name": "  Ána  Ruiz ", "company_domain": "acme.com"}) == "name:ana ruiz@acme.com"
    assert schema.person_key({"full_name": "Ana", "company_domain": "UNKNOWN"}) == ""


# ---------- import_list ----------

def test_import_maps_common_headers_and_marks_what_the_user_provided(tmp_path):
    src = write_csv(tmp_path / "list.csv", ["First Name", "Last Name", "Job Title", "Company Name", "Website", "Email", "Country", "Favorite color"], [
        ["Ana", "Ruiz", "VP Sales", "Acme", "https://www.acme.com", "ana@acme.com", "MX", "blue"],
    ])
    report = importer.run(src, today=TODAY)
    assert report["mapping"]["Job Title"] == "title"
    assert report["unmapped"] == ["Favorite color"]
    row = report["rows"][0]
    assert row["full_name"] == "Ana Ruiz"
    assert row["company_domain"] == "acme.com"
    assert row["email_status"] == "unknown"
    assert row["source"] == f"provided:list {TODAY}"
    assert row["ring"] == "0-provided"
    assert row["customer_flag"] == "UNKNOWN" and row["do_not_contact"] == "UNKNOWN"
    assert row["status"] == "new" and row["icp_score"] == ""
    assert set(row["provided_fields"].split(";")) >= {"full_name", "title", "company", "company_domain", "email", "location"}
    assert "favorite" not in json.dumps(row).lower()


def test_import_fills_gaps_with_unknown_and_lists_what_to_enrich(tmp_path):
    src = write_csv(tmp_path / "list.csv", ["name", "company"], [["Ana Ruiz", "Acme"]])
    report = importer.run(src, today=TODAY)
    row = report["rows"][0]
    assert row["company_domain"] == "UNKNOWN" and row["title"] == "UNKNOWN" and row["location"] == "UNKNOWN"
    assert report["to_enrich"]["company_domain"] == 1
    assert "company_domain" not in row["provided_fields"].split(";")


def test_a_company_only_list_becomes_account_rows_to_find_people_for(tmp_path):
    src = write_csv(tmp_path / "accounts.csv", ["Company", "Domain"], [["Acme", "acme.com"], ["Acme Inc", "www.acme.com"], ["Beta", ""]])
    report = importer.run(src, today=TODAY)
    assert report["accounts"] == 2
    assert [row["full_name"] for row in report["rows"]] == ["UNKNOWN", "UNKNOWN"]
    assert [item["line"] for item in report["duplicates"]] == [3]
    staged = write_leads(tmp_path / "staged.csv", report["rows"], extra=["provided_fields"])
    assert messages(checker.check_file(staged, today=TODAY, staging=True)) == []
    assert any("full_name" in m for m in messages(checker.check_file(staged, today=TODAY)))


def test_import_takes_the_domain_from_a_work_email_but_not_a_free_mailbox(tmp_path):
    src = write_csv(tmp_path / "list.csv", ["name", "company", "email"], [
        ["Ana Ruiz", "Acme", "ana@acme.com"],
        ["Bo Li", "Beta", "bo@gmail.com"],
    ])
    rows = importer.run(src, today=TODAY)["rows"]
    assert rows[0]["company_domain"] == "acme.com"
    assert "company_domain" not in rows[0]["provided_fields"].split(";")
    assert rows[1]["company_domain"] == "UNKNOWN"


def test_import_reads_tab_separated_files_and_explicit_maps(tmp_path):
    src = write_csv(tmp_path / "list.tsv", ["Person", "Org", "Org site"], [["Ana Ruiz", "Acme", "acme.com"]], delimiter="\t")
    report = importer.run(src, today=TODAY, overrides={"Person": "full_name", "Org": "company", "Org site": "company_domain"})
    assert report["rows"][0]["company_domain"] == "acme.com"
    assert report["unmapped"] == []


def test_import_rejects_rows_with_nothing_to_key_on_and_suppressed_rows(tmp_path):
    suppress = write_csv(tmp_path / "suppress.csv", ["value", "reason", "added_at"], [["beta.com", "customer", "2026-11-01"], ["cy@gamma.com", "asked", "2026-11-01"]])
    src = write_csv(tmp_path / "list.csv", ["name", "company", "website", "email", "do not contact"], [
        ["", "", "", "", ""],
        ["Bo Li", "Beta", "beta.com", "", ""],
        ["Cy Ko", "Gamma", "gamma.com", "cy@gamma.com", ""],
        ["Di Wu", "Delta", "delta.com", "", "yes"],
        ["Ana Ruiz", "Acme", "acme.com", "", "no"],
    ])
    report = importer.run(src, today=TODAY, suppress=suppress)
    reasons = {item["line"]: item["reason"] for item in report["rejected"]}
    assert reasons[2].startswith("no name")
    assert "suppress" in reasons[3] and "suppress" in reasons[4]
    assert "do_not_contact" in reasons[5]
    assert [row["full_name"] for row in report["rows"]] == ["Ana Ruiz"]
    assert report["rows"][0]["do_not_contact"] == "false"


def test_import_skips_duplicates_inside_the_list_and_against_leads_csv(tmp_path):
    existing = write_leads(tmp_path / "leads.csv", [lead(full_name="Ana Ruiz", company_domain="acme.com")])
    src = write_csv(tmp_path / "list.csv", ["name", "company", "website", "email"], [
        ["Ana Ruiz", "Acme", "acme.com", ""],
        ["Bo Li", "Beta", "beta.com", "bo@beta.com"],
        ["Bo Li", "Beta", "https://beta.com", ""],
        ["Robert Li", "Beta", "beta.com", "bo@beta.com"],
    ])
    report = importer.run(src, today=TODAY, existing=existing)
    kinds = sorted((item["line"], item["matches"]) for item in report["duplicates"])
    assert kinds == [(2, "leads.csv"), (4, "line 3"), (5, "line 3")]
    assert [row["full_name"] for row in report["rows"]] == ["Bo Li"]


def test_import_keeps_a_verification_status_only_from_a_known_value(tmp_path):
    src = write_csv(tmp_path / "list.csv", ["name", "company", "email", "email status"], [
        ["Ana Ruiz", "Acme", "ana@acme.com", "Valid"],
        ["Bo Li", "Beta", "bo@beta.com", "looks fine"],
    ])
    rows = importer.run(src, today=TODAY)["rows"]
    assert rows[0]["email_status"] == "valid"
    assert rows[1]["email_status"] == "unknown"


def test_import_cli_prints_a_staging_csv_that_the_row_checker_accepts(tmp_path, capsys):
    src = write_csv(tmp_path / "list.csv", ["name", "company", "website", "title", "location"], [["Ana Ruiz", "Acme", "acme.com", "VP Sales", "MX"]])
    assert importer.main(["--input", str(src), "--today", TODAY, "--format", "csv"]) == 0
    staged = tmp_path / "staged.csv"
    staged.write_text(capsys.readouterr().out)
    header = next(csv.reader(io.StringIO(staged.read_text())))
    assert header == schema.COLUMNS + ["provided_fields"]
    result = checker.check_file(staged, today=TODAY)
    assert messages(result) == []


def test_spanish_headers_map_without_help(tmp_path):
    src = write_csv(tmp_path / "lista.csv", ["Nombre", "Apellido", "Puesto", "Empresa", "Sitio web", "Correo electrónico", "Ciudad", "País"], [
        ["Ana", "Ruiz", "VP Ventas", "Acme", "acme.mx", "ana@acme.mx", "CDMX", "MX"],
    ])
    report = importer.run(src, today=TODAY)
    assert report["unmapped"] == []
    row = report["rows"][0]
    assert (row["full_name"], row["title"], row["company_domain"], row["location"]) == ("Ana Ruiz", "VP Ventas", "acme.mx", "CDMX, MX")


def test_a_list_with_no_name_or_company_column_stops_and_asks_for_a_map(tmp_path, capsys):
    src = write_csv(tmp_path / "list.csv", ["Who", "Where"], [["Ana", "Acme"]])
    report = importer.run(src, today=TODAY)
    assert report["staged"] == 0 and "--map" in report["error"]
    assert importer.main(["--input", str(src)]) == 1
    assert "--map" in capsys.readouterr().err


def test_import_cli_fails_clearly_on_a_missing_file_or_bad_map(tmp_path, capsys):
    assert importer.main(["--input", str(tmp_path / "nope.csv")]) == 1
    assert "not found" in capsys.readouterr().err
    src = write_csv(tmp_path / "list.csv", ["name"], [["Ana"]])
    assert importer.main(["--input", str(src), "--map", "name=shoe_size"]) == 1
    assert "shoe_size" in capsys.readouterr().err


# ---------- check_leads ----------

def test_a_clean_file_passes_and_counts_unknowns(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [lead(title="UNKNOWN")])
    result = checker.check_file(path, today=TODAY)
    assert messages(result) == []
    assert result["unknown"]["title"] == 1 and result["rows"] == 1


def test_required_cells_must_be_filled_or_unknown(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [lead(title="", source="", company_domain="UNKNOWN")])
    found = " ".join(messages(checker.check_file(path, today=TODAY)))
    assert "title is empty" in found
    assert "source is empty" in found
    assert "company_domain" in found and "key" in found


def test_staging_files_may_wait_for_a_domain(tmp_path):
    path = write_leads(tmp_path / "inbox.csv", [lead(company_domain="UNKNOWN")], extra=["provided_fields"])
    assert messages(checker.check_file(path, today=TODAY, staging=True)) == []


def test_signals_need_a_url_a_date_and_a_matching_status(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [
        lead(signals="hiring SDRs | https://acme.com/jobs/1 | 2026-12-01", signal_status="verified"),
        lead(full_name="Bo", signals="hiring SDRs | acme jobs page | 2026-12-01", signal_status="verified"),
        lead(full_name="Cy", signals="launch | https://acme.com/blog | 2026-12-01; post | https://x.com/a/1 | 2026-12-02", signal_status="verified"),
        lead(full_name="Di", signals="launch | https://acme.com/blog | 2027-01-01", signal_status="verified"),
        lead(full_name="Ed", signals="launch | https://acme.com/blog | 2026-08-01", signal_status="verified"),
        lead(full_name="Fy", signals="launch | https://acme.com/blog | 2026-08-01", signal_status="stale"),
    ])
    found = messages(checker.check_file(path, today=TODAY))
    assert len([m for m in found if "url" in m]) == 1
    assert len([m for m in found if "signal_status" in m and "count" in m]) == 1
    assert len([m for m in found if "future" in m]) == 1
    assert len([m for m in found if "older than 90 days" in m]) == 1
    assert len(found) == 4


def test_email_rules(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [
        lead(email="ana@acme.com", email_status=""),
        lead(full_name="Bo", email="", email_status="valid"),
        lead(full_name="Cy", email="cy@acme.com", email_status="probably"),
        lead(full_name="Di", email="UNKNOWN", email_status=""),
    ])
    found = messages(checker.check_file(path, today=TODAY))
    assert len(found) == 3
    assert any("email_status" in m and "empty" in m for m in found)


def test_scores_need_a_scorer_and_a_reason(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [lead(icp_score="80", why_score="")])
    found = " ".join(messages(checker.check_file(path, today=TODAY)))
    assert "scoring.md" in found and "why_score" in found
    (tmp_path / "scoring.md").write_text("# Scoring\n")
    path = write_leads(tmp_path / "leads.csv", [lead(icp_score="80", why_score="must-haves 1-3, hiring signal")])
    assert messages(checker.check_file(path, today=TODAY)) == []


def test_duplicates_and_closed_lists(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [
        lead(),
        lead(full_name="ana ruiz", email="ana@acme.com", email_status="unknown"),
        lead(full_name="Bo", status="maybe", customer_flag="yes"),
    ])
    found = " ".join(messages(checker.check_file(path, today=TODAY)))
    assert "duplicate" in found and "line 2" in found
    assert "status 'maybe'" in found
    assert "customer_flag" in found


def test_nobody_reaches_a_seller_while_the_crm_was_not_checked(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [lead(status="sent-to-seller", customer_flag="UNKNOWN")])
    assert any("sent-to-seller" in m for m in messages(checker.check_file(path, today=TODAY)))


def test_suppressed_rows_must_be_closed(tmp_path):
    (tmp_path / "suppress.csv").write_text("value,reason,added_at\nacme.com,customer,2026-11-01\n")
    path = write_leads(tmp_path / "leads.csv", [lead(), lead(full_name="Bo", status="do-not-contact")])
    found = messages(checker.check_file(path, today=TODAY))
    assert len(found) == 1 and "suppress" in found[0]


def test_provided_values_never_name_unknown_columns(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [lead(provided_fields="full_name;shoe_size")], extra=["provided_fields"])
    assert any("shoe_size" in m for m in messages(checker.check_file(path, today=TODAY)))


def test_check_flag_and_project_default(tmp_path, capsys):
    leads = tmp_path / ".heyeddi" / "docs" / "gtm" / "leads"
    leads.mkdir(parents=True)
    write_leads(leads / "leads.csv", [lead(source="")])
    assert checker.main(["--project", str(tmp_path), "--check", "--today", TODAY]) == 1
    assert json.loads(capsys.readouterr().out)["errors"] == 1
    assert checker.main(["--project", str(tmp_path / "nothing")]) == 1


def test_someone_who_works_alone_is_keyed_by_a_public_profile(tmp_path):
    solo = lead(full_name="Manu Cerda", company="Independent", company_domain="UNKNOWN",
                profile_url="https://github.com/manu-example")
    path = write_leads(tmp_path / "leads.csv", [solo], extra=["profile_url"])
    assert messages(checker.check_file(path, today=TODAY)) == []
    assert schema.account_key(solo) == "url:github.com/manu-example"
    assert schema.person_key(solo) == "url:github.com/manu-example"


def test_independent_without_a_profile_or_a_bad_profile_still_fails(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [
        lead(company="Independent", company_domain="UNKNOWN", profile_url=""),
        lead(full_name="Bo", company="Independent", company_domain="UNKNOWN", profile_url="github.com/bo"),
        lead(full_name="Cy", company="Acme", company_domain="UNKNOWN", profile_url="https://github.com/cy"),
    ], extra=["profile_url"])
    found = messages(checker.check_file(path, today=TODAY))
    assert len([m for m in found if "company_domain is UNKNOWN" in m]) == 3
    assert any("profile_url 'github.com/bo'" in m for m in found)


def test_two_people_on_the_same_code_host_are_not_duplicates(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [
        lead(full_name="Ana", company="Independent", company_domain="UNKNOWN", profile_url="https://github.com/ana"),
        lead(full_name="Bo", company="Independent", company_domain="UNKNOWN", profile_url="https://github.com/bo"),
        lead(full_name="Ana R", company="Independent", company_domain="UNKNOWN", profile_url="https://github.com/Ana/"),
    ], extra=["profile_url"])
    found = messages(checker.check_file(path, today=TODAY))
    assert len(found) == 1 and "duplicate of line 2" in found[0]


def test_a_suppressed_profile_blocks_that_person_not_the_whole_host(tmp_path):
    (tmp_path / "suppress.csv").write_text("value,reason,added_at\nhttps://github.com/ana,asked not to be contacted,2026-12-01\n")
    path = write_leads(tmp_path / "leads.csv", [
        lead(full_name="Ana", company="Independent", company_domain="UNKNOWN", profile_url="https://github.com/ana"),
        lead(full_name="Bo", company="Independent", company_domain="UNKNOWN", profile_url="https://github.com/bo"),
    ], extra=["profile_url"])
    found = messages(checker.check_file(path, today=TODAY))
    assert len(found) == 1 and "suppress" in found[0] and "github.com/ana" in found[0]


def test_a_file_outside_leads_still_gets_the_project_suppress_list(tmp_path, capsys):
    leads = tmp_path / ".heyeddi" / "docs" / "gtm" / "leads"
    leads.mkdir(parents=True)
    (leads / "suppress.csv").write_text("value,reason,added_at\nacme.com,customer,2026-11-01\n")
    elsewhere = tmp_path / "scratch"
    elsewhere.mkdir()
    write_leads(elsewhere / "batch.csv", [lead()])
    assert checker.main(["--project", str(tmp_path), "--file", str(elsewhere / "batch.csv"), "--check", "--today", TODAY]) == 1
    out = json.loads(capsys.readouterr().out)
    assert any("suppress" in f["message"] for f in out["findings"] if f["severity"] == "error")


def test_a_missing_suppress_list_is_a_warning_not_silence(tmp_path):
    path = write_leads(tmp_path / "leads.csv", [lead()])
    result = checker.check_file(path, today=TODAY)
    assert messages(result) == []
    assert any("no suppress.csv" in m for m in messages(result, "warn"))


artifacts = load_skill_script("heyeddi-gtm-leads", "check_artifacts")
SPEC = json.loads((SKILL / "scripts" / "artifacts.json").read_text())


def gold(tmp_path: Path, labels: list[str]) -> Path:
    leads = tmp_path / ".heyeddi" / "docs" / "gtm" / "leads"
    leads.mkdir(parents=True, exist_ok=True)
    rows = "\n".join(f"| {i} | lead {i} | https://example.com/{i} | {label} | cites M1 |" for i, label in enumerate(labels, 1))
    (leads / "gold-set.md").write_text(
        "# Gold set\n\n## Version\nv1\n\n## Labels\n| # | Lead | Source URL | Label | Why |\n|---|---|---|---|---|\n"
        f"{rows}\n\n## Economics\nMinutes spent: 60\n\n## Changelog\n- v1\n")
    return tmp_path


def gold_findings(root: Path, present_only: bool) -> list[dict]:
    result = artifacts.check(root, SPEC, present_only=present_only)
    return [f for f in result["findings"] if f.get("file") == "leads/gold-set.md"]


def test_an_unlabelled_gold_set_does_not_pass(tmp_path):
    root = gold(tmp_path, [""] * 12)
    assert any("need 10" in f["message"] and f["severity"] == "warn" for f in gold_findings(root, True))
    assert any("need 10" in f["message"] and f["severity"] == "error" for f in gold_findings(root, False))


def test_a_labelled_gold_set_needs_three_rejects_and_known_labels(tmp_path):
    root = gold(tmp_path, ["strong"] * 8 + ["reject", "maybe"])
    found = [f["message"] for f in gold_findings(root, False)]
    assert any("need 10" in m for m in found)
    assert any("labelled reject, need 3" in m for m in found)
    assert any("'maybe'" in m for m in found)
    root = gold(tmp_path, ["strong"] * 5 + ["weak"] * 2 + ["reject"] * 3)
    assert gold_findings(root, False) == []


def test_a_threshold_needs_a_number(tmp_path):
    leads = tmp_path / ".heyeddi" / "docs" / "gtm" / "leads"
    leads.mkdir(parents=True)
    body = "# Scoring\n\n## Method\nx\n\n## Rule gate\nx\n\n## Points\nx\n\n## Threshold\n{}\n\n## Rationale\nx\n\n## Calibration\nx\n"
    (leads / "scoring.md").write_text(body.format("Not set yet: calibrate in step 6 on gold set v1."))
    found = [f for f in artifacts.check(tmp_path, SPEC, present_only=True)["findings"] if f.get("file") == "leads/scoring.md"]
    assert any("no number" in f["message"] for f in found)
    (leads / "scoring.md").write_text(body.format("Act at 70 and above."))
    found = [f for f in artifacts.check(tmp_path, SPEC, present_only=True)["findings"] if f.get("file") == "leads/scoring.md"]
    assert not any("no number" in f["message"] for f in found)


def test_the_skill_documents_solo_builders_and_the_github_rule():
    text = (SKILL / "SKILL.md").read_text() + (SKILL / "reference" / "playbook.md").read_text()
    assert "Independent" in text and "profile_url" in text
    assert "Acceptable Use Policies" in text


# ---------- docs stay in step with the code ----------

def test_the_template_columns_match_the_shared_schema():
    text = (SKILL / "reference" / "templates.md").read_text()
    block = json.loads(text.split("```json", 1)[1].split("```", 1)[0])
    assert block["lead_columns"] == schema.COLUMNS
    spec = json.loads((SKILL / "scripts" / "artifacts.json").read_text())
    assert spec["csv"][0]["columns"] == schema.COLUMNS


def test_the_manifest_lists_the_new_tools():
    manifest = json.loads((SKILL / "manifest.json").read_text())
    scripts = {tool["script"] for tool in manifest["tools"]}
    assert {"scripts/import_list.py", "scripts/check_leads.py"} <= scripts
    for tool in manifest["tools"]:
        assert (SKILL / tool["script"]).is_file()


def test_the_skill_documents_the_provided_list_path():
    text = (SKILL / "SKILL.md").read_text()
    assert "import_list.py" in text and "check_leads.py" in text
    playbook = (SKILL / "reference" / "playbook.md").read_text()
    assert "## 5b." in playbook or "Provided list" in playbook
