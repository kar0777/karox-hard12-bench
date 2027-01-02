You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

A composite value coerced into a composite type with a `@Nat` component is obligated nowhere unless it is built at the site

A composite value stored in, or bound at, a composite type whose component is `@Nat` is obligated nowhere when the value is not built at that site. An `@Int` component then reaches a `@Nat` slot with `vera verify` clean, and only a later scalar bind's guard traps it. In the widening direction, a `@Nat` component above `i64.MAX` comes back from an `@Int` slot as -1. Measured on `main` at 6dc41d40, `release/v0.2.0` at 7a05a6a2, and PR #1537.

## Reproduction

```vera
private data Wrap<A> { W(A) }

public fn element(@Int -> @Nat)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<Wrap<Nat>> = [W(@Int.0)];
  match @Array<Wrap<Nat>>.0[0] { W(@Nat) -> @Nat.0 }
}

public fn rebound(@Int -> @Nat)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Tuple<Int, Int> = Tuple(1, @Int.0);
  match W(@Tuple<Int, Int>.0) {
    W(@Tuple<Int, Nat>) -> match @Tuple<Int, Nat>.0 { Tuple(@Int, @Nat) -> @Nat.0 }
  }
}

public fn widen(@Nat -> @Int)
  requires(true)
  ensures(true)
  effects(pure)
{
  let @Array<Wrap<Int>> = [W(@Nat.0)];
  match @Array<Wrap<Int>>.0[0] { W(@Int) -> @Int.0 }
}
```

Each function in its own file:

| | `main` 6dc41d40 | release 7a05a6a2 | PR #1537 |
|---|---|---|---|
| `element`, `-- -5` | verify clean, run traps at the inner bind | same | same |
| `rebound`, `-- -5` | verify clean, run traps at the inner bind | same | same |
| `widen`, `-- 18446744073709551615` | -1, no obligation | -1 | -1 |

`element` and `rebound` should fail `vera verify` with E503 at the store or the bind. `widen` should trap on the widening guard.

## Cause

The narrowing and widening legs obligate a pattern's SCALAR bindings. A composite binding (`W(@Tuple<Int, Nat>)`), and an array element built as a composite, obligate none of their components. `_check_array_lit` also synthesizes each element with no expected type, so `W(@Int.0)` in `[W(@Int.0)]` is a `Wrap<Int>` stored in an `Array<Wrap<Nat>>`, and the element's own construction obligates nothing. PR #1537 makes a composite binding the context of a construction built at that site, so `match W([@Int.0]) { W(@Array<Nat>) -> … }` and `match W(Tuple(1, @Int.0)) { W(@Tuple<Int, Nat>) -> … }` are now E503. A value that is not built there is still unobligated.

## Fix direction

Obligate a composite coercion component by component, through the same component classifier the scalar legs read, at every site where a composite value meets a declared composite type: an array element, a composite pattern binding, and a call argument. Guard the components that cannot be proved.

## Related

- #1440: the `@Nat` sign guard at array-element and Map-value stores.
- #1503 and PR #1537: the component classifier.

