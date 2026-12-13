<!-- Draft for the repo root README (readiness item 2). <owner> is set by the identity decision. -->
# Nome

**A big language for small weights.**

Nome is a JVM language and toolchain built so that *small* language models (the 4–12B models
you run on your own GPU with Ollama, or small hosted ones) can write, edit and verify working
software. Where runtime speed and reliable LLM generation pull in different directions, Nome
picks what the model gets right.

It is an experiment, and the experiment needs you: run your model against it and tell us what
happened.

## Try it in 5 minutes

Needs Java 25 and Git.

```
git clone --recurse-submodules https://github.com/<owner>/nome
cd nome/toolchain && ./gradlew -q installDist
```

Write `hamming.nome`:

```
module Hamming

fn distance(a: String, b: String): Int {
  if (len(a) != len(b)) { fail("strands must be of equal length") }
  var count: Int = 0
  var i: Int = 0
  while (i < len(a)) {
    if (a[i] != b[i]) { count = count + 1 }
    i = i + 1
  }
  return count
}
```

Grade it against Exercism's canonical tests:

```
build/install/nome/bin/nome exercism run hamming hamming.nome
```

## Point your model at it

Give your model the one-page language reference (`toolchain/docs/`) and an exercise, and let it
write the solution. The bench script does the whole loop for any Ollama or OpenAI-compatible
endpoint. See [the small-model guide](docs/small-model-guide.md).

## Tell us what happened

Open an issue with the "I tried Nome with <model>" template: model, quantization, context size,
what passed, what broke. Failures are as useful as passes.

## License

Apache-2.0.
