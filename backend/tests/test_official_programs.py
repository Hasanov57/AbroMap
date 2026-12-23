"""Guard the hand-checked program file: sources, taxonomy, currencies and honest statuses."""

import re
import sys
from datetime import date

import pytest
from sqlalchemy import func, select

from app.catalog import load_data
from app.ingestion.import_service import import_ror
from app.matching import evaluate
from app.models import AcademicField, Program, University
from app.schemas import StudentProfile
from scripts import import_official_sample

DATA = load_data("official_sample.json")


@pytest.mark.parametrize("item", DATA["programs"], ids=lambda item: f"{item['source_publisher']}: {item['name']}")
def test_program_entry_is_complete_and_consistent(item):
    requirement = item["requirement"]
    assert item["official_url"].startswith("https://") and requirement["source_url"].startswith("https://")
    assert item["degree"] in {"bachelor", "master", "phd"}
    if "tuition_amount" in item:
        assert item["tuition_currency"] in load_data("exchange_rates.json")["per_eur"]
        assert item["tuition_period"] in {"year", "program"}
    if "application_deadline" in item:
        date.fromisoformat(item["application_deadline"])
    # A source without a stated intake year must never be shown as current.
    if requirement["academic_year"] == "not stated":
        assert requirement["status"] == "year_unverified"
    else:
        assert re.fullmatch(r"\d{4}/\d{4}", requirement["academic_year"])
    assert ("min_gpa" in requirement) == ("gpa_scale" in requirement)
    assert 0 < requirement.get("ielts_min", 6) <= 9


def test_program_keys_are_unique():
    keys = [(item["ror_id"], item["official_url"], item["name"], item["degree"]) for item in DATA["programs"]]
    assert len(keys) == len(set(keys))


@pytest.fixture
def loaded(db, monkeypatch):
    import_ror(db, load_data("ror_official_sample.json"), dry_run=False)

    class Same:
        def __enter__(self): return db
        def __exit__(self, *_): return False

    monkeypatch.setattr(import_official_sample, "SessionLocal", Same)
    monkeypatch.setattr(sys, "argv", ["import_official_sample", "--execute"])
    import_official_sample.main()
    import_official_sample.main()
    return db


def test_import_is_repeatable_and_mapped(loaded):
    assert loaded.scalar(select(func.count(Program.id))) == len(DATA["programs"])
    assert loaded.scalar(select(func.count(Program.id)).where(Program.academic_field_id.is_(None))) == 0
    assert loaded.scalar(select(func.count(AcademicField.id))) == 380


def test_foreign_tuition_keeps_amount_and_converts(loaded):
    program = loaded.scalar(select(Program).join(University).where(
        University.name == "University of Debrecen", Program.name == "Computer Science"))
    assert (program.tuition_amount, program.tuition_currency) == (7000, "USD")
    assert program.tuition_eur == round(7000 / load_data("exchange_rates.json")["per_eur"]["USD"])
    result = evaluate(StudentProfile(degree="bachelor", field="computer-science", budget_eur=7000,
                                     budget_period="year"), program)
    assert result.checks["finance"] == "met"
    assert "tuition_converted_to_eur" in result.notes


def test_well_documented_program_can_be_a_strong_match(loaded):
    program = loaded.scalar(select(Program).join(University).where(
        University.name == "Vilnius University", Program.name == "Management"))
    result = evaluate(StudentProfile(degree="bachelor", field="management", gpa=85, gpa_scale=100, ielts=6.5,
                                     budget_eur=7000, budget_period="year", intake_year=2027), program)
    assert result.category == "strong_match" and result.uncertainty == []
