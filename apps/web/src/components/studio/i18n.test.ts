import { describe, expect, test } from "bun:test";

import { FIELD_ORDER, LANGUAGES, UI } from "./i18n";

describe("UI dictionary", () => {
  test("every language carries the same keys as English", () => {
    const reference = Object.keys(UI.en).sort();
    const fieldReference = Object.keys(UI.en.fields).sort();

    for (const { id } of LANGUAGES) {
      expect(Object.keys(UI[id]).sort()).toEqual(reference);
      expect(Object.keys(UI[id].fields).sort()).toEqual(fieldReference);
    }
  });

  test("every field has a non-empty label in every language", () => {
    for (const { id } of LANGUAGES) {
      for (const field of FIELD_ORDER) {
        expect(UI[id].fields[field]).toBeTruthy();
      }
    }
  });
});
