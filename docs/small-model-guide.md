<!-- Draft for docs/small-model-guide.md (readiness item 3). Check against the language revision in force before publishing: the toolchain's default grammar may have moved past sketch 0. -->
# Point your model at Nome

This guide runs a small model through Exercism problems written in Nome and grades every answer.

## 1. Build the CLI

```
git clone --recurse-submodules https://github.com/<owner>/nome
cd nome/toolchain && ./gradlew -q installDist && cd ..
```

## 2. Tell the bench where your model is

Edit `research/endpoints.json` and add your endpoint. Any OpenAI-compatible server works:

```json
{
  "mybox": {"base_url": "http://localhost:11434", "api_key_env": null, "num_ctx": 16384}
}
```

For Ollama, set a `num_ctx` your GPU can hold. Replies cut off by the context limit are reported
as `truncated`.

## 3. Run

```
python3 bench/exercism_bench.py --models mybox/gemma4:e4b-it-qat --n 3 --out bench/runs/mine
```

Each sample gets the language reference (`toolchain/docs/`), the exercise instructions, the
required signatures, and the exact error messages the tests expect. Useful flags:

- `--exercises hello-world,leap,hamming` picks the problems (the default is the six starters).
- `--repair` gives the model one retry with the compiler's errors.
- `--grammar sketch0-infer` tries the variant where local types are inferred.

Results go to `bench/runs/mine/summary.md`: pass counts per model and exercise, plus why each
failure failed (parse, compile, test).

## 4. Prompting by hand

If you'd rather drive the model yourself, the prompt is: the reference doc, then "Write a Nome
module that …", then the signatures. Grade with
`toolchain/build/install/nome/bin/nome exercism run <exercise> <file.nome>`.

## 5. Report back

Open an "I tried Nome with <model>" issue and paste `summary.md`.
