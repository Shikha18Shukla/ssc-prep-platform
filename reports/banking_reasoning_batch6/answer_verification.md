# Independent Answer Verification

Generated questions: 640
Generated questions marked verified: 640
Independent keys equal to answer keys: 640
Generated questions with unique-solution flag: 640
Preserved Clerk questions retained: 160

Independent verification methods for generated items:

- 160: independent_position_table_recomputation_with_misreading_elimination
- 160: Explicit graph enumeration: all hidden-fact combinations tested; typed BFS resolver on parents/spouses/siblings; unique label in every surviving model
- 80: Independent regex parse of published clues and change, exhaustive enumeration of all 7! = 5040 permutations, 1 surviving order; answer recomputed from the post-change state
- 50: Independent regex parse of published clues and change, exhaustive enumeration of all 8! = 40320 permutations, 1 surviving order; answer recomputed from the post-change state
- 30: Independent regex parse of published clues and change, exhaustive enumeration of all 6! = 720 permutations, 1 surviving order; answer recomputed from the post-change state
- 20: independent truth-table enumeration of all 16 two-valued assignments; premise-filtered rows determine whether each option is forced, impossible or open
- 20: independent truth-set comparison over all 2^n assignments; entailment, equivalence, contradiction and independence classified by inclusion and intersection
- 20: independent forward-chaining closure over Horn rules with a deletion test for each candidate; necessity requires loss of the conclusion when removed
- 20: independent enumeration of action coverage, hard-constraint breaches and ordered tie-break criteria; unique lexicographic minimum selected
- 20: independent causal screen over trigger, mechanism, temporal priority and blocking conditions, followed by an exclusivity count
- 20: independent fixed-order rubric over explicitly stated argument features; the first matched diagnostic label is the derived answer
- 20: independent constraint screen followed by lexicographic scoring over stated criteria; the unique eligible minimum is the derived selection
- 20: independent truth-table enumeration of 16 assignments with an exact true-statement count; a claim is selected only if it holds in every model

Each generated item carries an independently derived answer key from a separate solver path (permutation/constraint enumeration, alphabet transformation recomputation, family-graph traversal, or rule/decision evaluation). The key was compared with the question's answer before import; explanations were checked to prove the selected option and rule out alternatives.
