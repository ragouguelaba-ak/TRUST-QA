#!/usr/bin/env python3

import argparse

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REPLACEMENTS = {

    "org.springframework.boot.test.autoconfigure.web.servlet.":
        "org.springframework.boot.webmvc.test.autoconfigure.",

    "org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest":
        "org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest",

    "org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase":
        "org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase",

    "com.fasterxml.jackson.databind.":
        "tools.jackson.databind.",

    "com.fasterxml.jackson.core.":
        "tools.jackson.core.",

    "org.testcontainers.containers.PostgreSQLContainer":
        "org.testcontainers.postgresql.PostgreSQLContainer",

    "PostgreSQLContainer<?>":
        "PostgreSQLContainer",

    "new PostgreSQLContainer<>(":
        "new PostgreSQLContainer("
}


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true"
    )

    args = parser.parse_args()

    changed = 0

    directories = [
        ROOT / "src" / "main" / "java",
        ROOT / "src" / "test" / "java"
    ]

    for directory in directories:

        for file in sorted(directory.rglob("*.java")):

            original = file.read_text(encoding="utf-8")

            updated = original

            for old, new in REPLACEMENTS.items():
                updated = updated.replace(old, new)

            if updated == original:
                continue

            changed += 1

            print(file.relative_to(ROOT))

            if args.apply:

                file.write_text(
                    updated,
                    encoding="utf-8"
                )

    print("-" * 60)
    print(f"Affected files: {changed}")

    if args.apply:
        print("Migration replacements applied.")
    else:
        print("Preview only. No files modified.")


if __name__ == "__main__":
    main()