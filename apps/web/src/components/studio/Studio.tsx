import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";

import {
  generatorOptions,
  generatorRandomize,
  historyFavorite,
  historyList,
} from "@/api/generated/sdk.gen";
import type {
  GeneratedFields,
  PromptRow,
  RandomizeResponse,
} from "@/api/generated/types.gen";
import { unwrap } from "@/api/unwrap";

import { FIELD_ORDER, LANGUAGES, UI, type Lang } from "./i18n";

type FieldName = keyof GeneratedFields;

const LANG_STORAGE_KEY = "ragafusion-lang";

const CopyButton = ({ text, copy, copied }: { text: string; copy: string; copied: string }) => {
  const [done, setDone] = useState(false);

  return (
    <button
      type="button"
      className="rounded-md border border-neutral-700 px-3 py-1 text-xs text-neutral-300 transition hover:border-neutral-500 hover:text-white"
      onClick={() => {
        void navigator.clipboard.writeText(text).then(() => {
          setDone(true);
          setTimeout(() => setDone(false), 1500);
        });
      }}
    >
      {done ? copied : copy}
    </button>
  );
};

const PromptBox = ({
  title,
  text,
  copy,
  copied,
}: {
  title: string;
  text: string;
  copy: string;
  copied: string;
}) => (
  <section className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
    <div className="mb-2 flex items-center justify-between gap-2">
      <h2 className="text-sm font-semibold text-neutral-200">{title}</h2>
      <CopyButton text={text} copy={copy} copied={copied} />
    </div>
    <p className="whitespace-pre-wrap text-sm leading-relaxed text-neutral-300">{text}</p>
  </section>
);

export const Studio = () => {
  const queryClient = useQueryClient();
  const [lang, setLang] = useState<Lang>("en");
  const [result, setResult] = useState<RandomizeResponse | null>(null);
  const [locked, setLocked] = useState<Set<FieldName>>(new Set());
  const started = useRef(false);
  const t = UI[lang];

  useEffect(() => {
    const saved = window.localStorage.getItem(LANG_STORAGE_KEY) as Lang | null;
    if (saved === "en" || saved === "ml" || saved === "hi") {
      setLang(saved);
    }
  }, []);

  useEffect(() => {
    document.documentElement.lang = lang;
    window.localStorage.setItem(LANG_STORAGE_KEY, lang);
  }, [lang]);

  const options = useQuery({
    queryKey: ["generator-options"],
    queryFn: () => unwrap(generatorOptions({ throwOnError: true })),
    retry: false,
  });

  const history = useQuery({
    queryKey: ["history"],
    queryFn: () => unwrap(historyList({ throwOnError: true })),
    retry: false,
  });

  const randomize = useMutation({
    mutationFn: async (mode: "roll" | "surprise") => {
      const locks: Record<string, string | number> = {};
      if (mode === "roll" && result) {
        for (const field of locked) {
          locks[field] = result.fields[field];
        }
      }
      if (mode === "surprise") {
        setLocked(new Set());
      }
      return unwrap(generatorRandomize({ body: { locks }, throwOnError: true }));
    },
    onSuccess: (data) => {
      setResult(data);
      void queryClient.invalidateQueries({ queryKey: ["history"] });
    },
  });

  const favorite = useMutation({
    mutationFn: (row: PromptRow) =>
      unwrap(
        historyFavorite({
          path: { prompt_id: row.id },
          body: { favorite: !row.favorite },
          throwOnError: true,
        })
      ),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["history"] }),
  });

  // First visit: roll once so the page opens with a prompt instead of an empty form.
  useEffect(() => {
    if (options.data && !started.current) {
      started.current = true;
      randomize.mutate("roll");
    }
  });

  const toggleLock = (field: FieldName) => {
    setLocked((previous) => {
      const next = new Set(previous);
      if (next.has(field)) {
        next.delete(field);
      } else {
        next.add(field);
      }
      return next;
    });
  };

  const fields = result?.fields;
  const busy = randomize.isPending;

  const fieldHint = (field: FieldName): string | undefined => {
    const opts = options.data;
    if (!opts || !fields) return undefined;
    if (field === "raga") {
      return opts.ragas.find((raga) => raga.name === fields.raga)?.tradition;
    }
    if (field === "tala") {
      const tala = opts.talas.find((entry) => entry.name === fields.tala);
      return tala ? `${tala.beats}` : undefined;
    }
    if (field === "genre") {
      const genre = opts.genres.find((entry) => entry.name === fields.genre);
      return genre ? `${genre.bpm_min}–${genre.bpm_max} BPM` : undefined;
    }
    return undefined;
  };

  return (
    <main className="mx-auto flex min-h-full w-full max-w-5xl flex-col gap-6 p-6">
      <header className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h1 className="text-2xl font-bold tracking-tight text-white">{t.title}</h1>
          <div className="flex items-center gap-1 rounded-lg border border-neutral-800 p-1">
            {LANGUAGES.map((entry) => (
              <button
                key={entry.id}
                type="button"
                className={`rounded-md px-3 py-1 text-sm ${
                  lang === entry.id
                    ? "bg-neutral-700 text-white"
                    : "text-neutral-400 hover:text-neutral-200"
                }`}
                onClick={() => setLang(entry.id)}
              >
                {entry.label}
              </button>
            ))}
          </div>
        </div>
        <p className="text-sm text-neutral-400">{t.tagline}</p>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            disabled={busy}
            className="rounded-lg bg-violet-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:opacity-50"
            onClick={() => randomize.mutate("surprise")}
          >
            {t.surpriseMe}
          </button>
          <button
            type="button"
            disabled={busy}
            className="rounded-lg border border-neutral-700 px-4 py-2 text-sm text-neutral-200 transition hover:border-neutral-500 disabled:opacity-50"
            onClick={() => randomize.mutate("roll")}
          >
            {t.randomize}
          </button>
          <button
            type="button"
            disabled={busy}
            className="rounded-lg border border-neutral-700 px-4 py-2 text-sm text-neutral-200 transition hover:border-neutral-500 disabled:opacity-50"
            onClick={() => randomize.mutate("roll")}
          >
            {t.randomTrack}
          </button>
        </div>
        {randomize.error ? (
          <p className="text-sm text-red-400">
            {t.error}: {randomize.error.message}
          </p>
        ) : null}
      </header>

      <section aria-label={t.language} className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
        {FIELD_ORDER.map((field) => {
          const isLocked = locked.has(field);
          return (
            <div
              key={field}
              className={`rounded-xl border p-3 ${
                isLocked ? "border-violet-500/60 bg-violet-950/30" : "border-neutral-800 bg-neutral-900/60"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs uppercase tracking-wide text-neutral-500">
                  {t.fields[field]}
                </span>
                <button
                  type="button"
                  disabled={!fields}
                  aria-label={isLocked ? t.unlock : t.lock}
                  title={isLocked ? t.unlock : t.lock}
                  className="text-base leading-none disabled:opacity-30"
                  onClick={() => toggleLock(field)}
                >
                  {isLocked ? "🔒" : "🔓"}
                </button>
              </div>
              <p className="mt-1 text-sm font-medium text-neutral-100">
                {fields ? fields[field] : t.loading}
              </p>
              {fieldHint(field) ? (
                <p className="mt-0.5 text-xs text-neutral-500">{fieldHint(field)}</p>
              ) : null}
            </div>
          );
        })}
      </section>

      {result ? (
        <div className="flex flex-col gap-3">
          <PromptBox
            title={t.shortPrompt}
            text={result.short_prompt}
            copy={t.copy}
            copied={t.copied}
          />
          <PromptBox
            title={t.enhancedPrompt}
            text={result.enhanced_prompt}
            copy={t.copy}
            copied={t.copied}
          />
        </div>
      ) : null}

      <section className="flex flex-col gap-2">
        <h2 className="text-sm font-semibold text-neutral-200">{t.history}</h2>
        {history.error ? <p className="text-sm text-neutral-500">{t.historyUnavailable}</p> : null}
        {history.data && history.data.length === 0 ? (
          <p className="text-sm text-neutral-500">{t.noHistory}</p>
        ) : null}
        <ul className="flex flex-col gap-2">
          {history.data?.map((row) => (
            <li
              key={row.id}
              className="flex items-start justify-between gap-3 rounded-xl border border-neutral-800 bg-neutral-900/60 p-3"
            >
              <div className="min-w-0">
                <p className="truncate text-sm text-neutral-300">{row.short_prompt}</p>
                <p className="mt-1 text-xs text-neutral-500">
                  {new Date(row.created_at).toLocaleString()}
                </p>
              </div>
              <div className="flex shrink-0 items-center gap-2">
                <button
                  type="button"
                  className="rounded-md border border-neutral-700 px-2 py-1 text-xs text-neutral-300 hover:border-neutral-500"
                  onClick={() =>
                    setResult({
                      fields: row.fields as GeneratedFields,
                      short_prompt: row.short_prompt,
                      enhanced_prompt: row.enhanced_prompt,
                      history_id: row.id,
                    })
                  }
                >
                  {t.load}
                </button>
                <button
                  type="button"
                  aria-label={t.favorite}
                  title={t.favorite}
                  className="text-base leading-none"
                  onClick={() => favorite.mutate(row)}
                >
                  {row.favorite ? "⭐" : "☆"}
                </button>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
};
