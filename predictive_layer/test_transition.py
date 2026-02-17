from predictive_layer.transition_matrix import TransitionMatrix

tm = TransitionMatrix()

print("\n=== GLOBAL DIRECTIONAL PROBABILITIES ===")
print(tm.compute_global_probabilities())

print("\n=== CONDITIONAL DIRECTIONAL PROBABILITIES ===")

results = tm.compute_conditional_probabilities()

for key, value in results.items():
    print(key, value)
