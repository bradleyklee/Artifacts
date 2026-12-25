/- Six Leafs binary tree: the page 7 claim. Lean 4 core only, no Mathlib.
   STATUS: written but NOT yet compiled. -/

inductive K | H | C | D | S
  deriving DecidableEq

inductive T
  | leaf                        -- capped terminal
  | free                        -- open bar
  | node (k : K) (s a : T)      -- straight child, angled child
  deriving DecidableEq

open K T

/-- The five branch cards, page 3. -/
def unit : K → T
  | .H => node .H leaf free
  | .C => node .C free free
  | .D => node .D free leaf
  | .S => node .S leaf leaf

/-- All ways to insert one open bar of the second tree into the root of `x`. -/
def plugs (x : T) : T → List T
  | .leaf => []
  | .free => [x]
  | .node k s a =>
      (plugs x s).map (fun s' => T.node k s' a) ++
      (plugs x a).map (fun a' => T.node k s a')

/-- Rules 3 and 4: the new unit goes on a terminal, or goes around the root. -/
def step (states : List T) (k : K) : List T :=
  states.flatMap fun agg => plugs (unit k) agg ++ plugs agg (unit k)

def run : List K → List T
  | [] => []
  | k :: ks => ks.foldl step [unit k]

def target : T :=
  node .H leaf (node .C (unit .S) (node .D (unit .S) leaf))

/-- Rules 5 to 7. -/
def valid (w : List K) : Bool := (run w).any fun t => decide (t = target)

def kinds : List K := [.H, .C, .D, .S]

/-- The 60 words with one H, one C, one D and two S (rule 1). -/
def words : List (List K) :=
  (kinds.flatMap fun a => kinds.flatMap fun b => kinds.flatMap fun c =>
    kinds.flatMap fun d => kinds.map fun e => [a, b, c, d, e]).filter
  fun w => w.count .H == 1 && w.count .C == 1 && w.count .D == 1 && w.count .S == 2

/-- Page 8, reordered H < C < D < S. -/
def answerKey : List (List K) :=
  [[.H,.C,.D,.S,.S],
   [.H,.C,.S,.D,.S],
   [.C,.H,.D,.S,.S],
   [.C,.H,.S,.D,.S],
   [.C,.D,.H,.S,.S],
   [.C,.D,.S,.H,.S],
   [.C,.D,.S,.S,.H],
   [.C,.S,.H,.D,.S],
   [.C,.S,.D,.H,.S],
   [.C,.S,.D,.S,.H],
   [.D,.C,.H,.S,.S],
   [.D,.C,.S,.H,.S],
   [.D,.C,.S,.S,.H],
   [.D,.S,.C,.H,.S],
   [.D,.S,.C,.S,.H],
   [.S,.C,.H,.D,.S],
   [.S,.C,.D,.H,.S],
   [.S,.C,.D,.S,.H],
   [.S,.D,.C,.H,.S],
   [.S,.D,.C,.S,.H]]

set_option maxRecDepth 100000 in
theorem words_length : words.length = 60 := by decide +kernel

theorem answerKey_length : answerKey.length = 20 := by decide +kernel

set_option maxRecDepth 100000 in
theorem valid_words : words.filter valid = answerKey := by decide +kernel

#print axioms valid_words
