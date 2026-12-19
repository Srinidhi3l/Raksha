
import safety

print("\n===== SAFEROUTE INTEGRATION TESTS =====")

# TEST 1: Check normal route
route = [
    [17.4476, 78.3554],
    [17.4478, 78.3558],
    [17.4480, 78.3562]
]

result = safety.score_route(route)

required_keys = [
    "safety_score",
    "lighting_score",
    "activity_score",
    "shop_score"
]

assert isinstance(result, dict), "Result must be a dictionary."

for key in required_keys:
    assert key in result, "Missing key: " + key
    assert isinstance(result[key], (int, float)), (
        "Score must be numeric: " + key
    )
    assert 0 <= result[key] <= 100, (
        "Score outside 0-100: " + key
    )

print("TEST 1 PASSED: Correct output format and score ranges.")


# TEST 2: Check a route with many coordinates
long_route = [
    [17.4476 + i * 0.0001, 78.3554 + i * 0.0001]
    for i in range(100)
]

long_result = safety.score_route(long_route)

assert all(
    0 <= long_result[key] <= 100
    for key in required_keys
)

print("TEST 2 PASSED: Long route processed.")


# TEST 3: Check invalid route
try:
    safety.score_route([[17.44, 78.35]])
    raise AssertionError("Invalid route was accepted.")

except ValueError:
    print("TEST 3 PASSED: Invalid route rejected.")


# TEST 4: Check empty route
try:
    safety.score_route([])
    raise AssertionError("Empty route was accepted.")

except ValueError:
    print("TEST 4 PASSED: Empty route rejected.")


print("\n===== ALL TESTS COMPLETED =====")
