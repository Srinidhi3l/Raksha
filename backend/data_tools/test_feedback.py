
import json
import os
import safety

feedback_file = safety.FEEDBACK_FILE

# Preserve existing feedback before testing
file_existed = os.path.exists(feedback_file)

if file_existed:
    with open(feedback_file, "r", encoding="utf-8") as file:
        original_data = json.load(file)
else:
    original_data = []

print("\n===== FEEDBACK SYSTEM TEST =====")

try:

    # TEST 1: Valid feedback
    result = safety.save_feedback(
        "TEST_ROUTE",
        5,
        "Well-lit route"
    )

    assert result is True

    with open(feedback_file, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert len(saved_data) == len(original_data) + 1
    assert saved_data[-1]["route_id"] == "TEST_ROUTE"
    assert saved_data[-1]["rating"] == 5

    print("TEST 1 PASSED: Valid feedback saved.")

    # TEST 2: Invalid rating
    result = safety.save_feedback(
        "TEST_ROUTE",
        8,
        "Invalid rating"
    )

    assert result is False

    print("TEST 2 PASSED: Invalid rating rejected.")

finally:

    # Restore original feedback file
    if file_existed:
        with open(feedback_file, "w", encoding="utf-8") as file:
            json.dump(original_data, file, indent=4)
    elif os.path.exists(feedback_file):
        os.remove(feedback_file)

print("\nOriginal feedback data preserved.")
print("===== FEEDBACK TEST COMPLETED =====")
