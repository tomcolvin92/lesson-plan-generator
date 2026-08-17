from __future__ import annotations

import argparse

from .audio import add_audio_subcommands
from .pipeline import (
    build_lessons_one_to_fourteen,
    build_lessons_one_to_fifteen,
    build_lessons_one_to_eleven,
    build_lessons_one_to_six,
    build_lessons_one_to_ten,
    build_lessons_one_to_thirteen,
    build_lessons_one_to_twelve,
    build_lesson_eighteen_preview,
    build_lesson_nineteen_preview,
    build_lesson_seventeen_preview,
    build_lesson_sixteen_preview,
    build_lesson_twenty_one_preview,
    build_lesson_twenty_four_preview,
    build_lesson_twenty_five_preview,
    build_lesson_twenty_eight_preview,
    build_lesson_twenty_nine_preview,
    build_lesson_thirty_preview,
    build_lesson_thirty_one_preview,
    build_lesson_twenty_seven_preview,
    build_lesson_twenty_six_preview,
    build_lesson_twenty_three_preview,
    build_lesson_twenty_two_preview,
    build_lesson_twenty_preview,
    build_preview,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Mandarin controlled-listening workbook pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("preview", help="Generate, validate, and export lessons 1–3 only")
    six = subparsers.add_parser(
        "lessons-1-6",
        help="Generate Lessons 1–6 after explicit manual approval",
    )
    six.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–3 preview received manual approval and Lesson 6 checkpoint is desired.",
    )
    ten = subparsers.add_parser(
        "lessons-1-10",
        help="Generate Lessons 1–10 after explicit manual approval",
    )
    ten.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–3 preview received manual approval.",
    )
    eleven = subparsers.add_parser(
        "lessons-1-11",
        help="Generate Lessons 1–11 after explicit manual approval",
    )
    eleven.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–10 checkpoint received manual approval.",
    )
    twelve = subparsers.add_parser(
        "lessons-1-12",
        help="Generate Lessons 1–12 after explicit manual approval",
    )
    twelve.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–11 checkpoint received manual approval.",
    )
    thirteen = subparsers.add_parser(
        "lessons-1-13",
        help="Generate Lessons 1–13 after explicit manual approval",
    )
    thirteen.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–12 checkpoint received manual approval.",
    )
    fourteen = subparsers.add_parser(
        "lessons-1-14",
        help="Generate Lessons 1–14 after explicit manual approval",
    )
    fourteen.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–13 checkpoint received manual approval.",
    )
    fifteen = subparsers.add_parser(
        "lessons-1-15",
        help="Generate Lessons 1–15 after explicit manual approval",
    )
    fifteen.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–14 checkpoint received manual approval.",
    )
    sixteen_preview = subparsers.add_parser(
        "lesson-16-preview",
        help="Generate Lesson 16 as a words/sentences-only preview after explicit manual approval",
    )
    sixteen_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lessons 1–15 checkpoint received manual approval.",
    )
    seventeen_preview = subparsers.add_parser(
        "lesson-17-preview",
        help="Generate Lesson 17 review content after explicit manual approval",
    )
    seventeen_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 16 checkpoint received manual approval.",
    )
    eighteen_preview = subparsers.add_parser(
        "lesson-18-preview",
        help="Generate Lesson 18 review content after explicit manual approval",
    )
    eighteen_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 17 checkpoint received manual approval.",
    )
    nineteen_preview = subparsers.add_parser(
        "lesson-19-preview",
        help="Generate Lesson 19 review content after explicit manual approval",
    )
    nineteen_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 18 checkpoint received manual approval.",
    )
    twenty_preview = subparsers.add_parser(
        "lesson-20-preview",
        help="Generate Lesson 20 review content after explicit manual approval",
    )
    twenty_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 19 checkpoint received manual approval.",
    )
    twenty_one_preview = subparsers.add_parser(
        "lesson-21-preview",
        help="Generate Lesson 21 review content after explicit manual approval",
    )
    twenty_one_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 20 checkpoint received manual approval.",
    )
    twenty_two_preview = subparsers.add_parser(
        "lesson-22-preview",
        help="Generate Lesson 22 review content after explicit manual approval",
    )
    twenty_two_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 21 checkpoint received manual approval.",
    )
    twenty_three_preview = subparsers.add_parser(
        "lesson-23-preview",
        help="Generate Lesson 23 review content after explicit manual approval",
    )
    twenty_three_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 22 checkpoint received manual approval.",
    )
    twenty_four_preview = subparsers.add_parser(
        "lesson-24-preview",
        help="Generate Lesson 24 review content after explicit manual approval",
    )
    twenty_four_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 23 checkpoint received manual approval.",
    )
    twenty_five_preview = subparsers.add_parser(
        "lesson-25-preview",
        help="Generate Lesson 25 review content after explicit manual approval",
    )
    twenty_five_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 24 checkpoint received manual approval.",
    )
    twenty_six_preview = subparsers.add_parser(
        "lesson-26-preview",
        help="Generate Lesson 26 review content after explicit manual approval",
    )
    twenty_six_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 25 checkpoint received manual approval.",
    )
    twenty_seven_preview = subparsers.add_parser(
        "lesson-27-preview",
        help="Generate Lesson 27 review content after explicit manual approval",
    )
    twenty_seven_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 26 checkpoint received manual approval.",
    )
    twenty_eight_preview = subparsers.add_parser(
        "lesson-28-preview",
        help="Generate Lesson 28 review content after explicit manual approval",
    )
    twenty_eight_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 27 checkpoint received manual approval.",
    )
    twenty_nine_preview = subparsers.add_parser(
        "lesson-29-preview",
        help="Generate Lesson 29 review content after explicit manual approval",
    )
    twenty_nine_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 28 checkpoint received manual approval.",
    )
    thirty_preview = subparsers.add_parser(
        "lesson-30-preview",
        help="Generate Lesson 30 review content after explicit manual approval",
    )
    thirty_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 29 checkpoint received manual approval.",
    )
    thirty_one_preview = subparsers.add_parser(
        "lesson-31-preview",
        help="Generate Lesson 31 review content after explicit manual approval",
    )
    thirty_one_preview.add_argument(
        "--approved",
        action="store_true",
        help="Confirm that the Lesson 30 checkpoint received manual approval.",
    )
    add_audio_subcommands(subparsers)
    args = parser.parse_args()

    if hasattr(args, "handler"):
        result = args.handler(args)
        if result is not None:
            print(result)
    elif args.command == "preview":
        audit = build_preview(export_workbook=True)
        print(
            f"Preview passed: {audit.checks['lessons']} lessons, "
            f"{audit.checks['vocabulary_items']} vocabulary items, "
            f"{audit.checks['sentences']} sentences."
        )
        print("Manual review gate reached; lessons 4–60 were not generated.")
    elif args.command == "lessons-1-6":
        build_lessons_one_to_six(approved=args.approved, export_workbook=True)
    elif args.command == "lessons-1-10":
        build_lessons_one_to_ten(approved=args.approved, export_workbook=True)
    elif args.command == "lessons-1-11":
        build_lessons_one_to_eleven(approved=args.approved, export_workbook=True)
    elif args.command == "lessons-1-12":
        build_lessons_one_to_twelve(approved=args.approved, export_workbook=True)
    elif args.command == "lessons-1-13":
        build_lessons_one_to_thirteen(approved=args.approved, export_workbook=True)
    elif args.command == "lessons-1-14":
        build_lessons_one_to_fourteen(approved=args.approved, export_workbook=True)
    elif args.command == "lessons-1-15":
        build_lessons_one_to_fifteen(approved=args.approved, export_workbook=True)
    elif args.command == "lesson-16-preview":
        build_lesson_sixteen_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-17-preview":
        build_lesson_seventeen_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-18-preview":
        build_lesson_eighteen_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-19-preview":
        build_lesson_nineteen_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-20-preview":
        build_lesson_twenty_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-21-preview":
        build_lesson_twenty_one_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-22-preview":
        build_lesson_twenty_two_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-23-preview":
        build_lesson_twenty_three_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-24-preview":
        build_lesson_twenty_four_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-25-preview":
        build_lesson_twenty_five_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-26-preview":
        build_lesson_twenty_six_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-27-preview":
        build_lesson_twenty_seven_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-28-preview":
        build_lesson_twenty_eight_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-29-preview":
        build_lesson_twenty_nine_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-30-preview":
        build_lesson_thirty_preview(approved=args.approved, export_workbook=False)
    elif args.command == "lesson-31-preview":
        build_lesson_thirty_one_preview(approved=args.approved, export_workbook=False)


if __name__ == "__main__":
    main()
