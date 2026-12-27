document.addEventListener("DOMContentLoaded", function () {
    const subjectsContainer = document.getElementById("subjects-container");
    const addSubjectButton = document.getElementById("add-subject");

    if (!subjectsContainer || !addSubjectButton) {
        return;
    }

    const today = new Date().toISOString().split("T")[0];

    function setMinimumDate(block) {
        const dateInput = block.querySelector('input[type="date"]');
        if (dateInput) {
            dateInput.min = today;
        }
    }

    subjectsContainer.querySelectorAll(".subject-block").forEach(setMinimumDate);

    addSubjectButton.addEventListener("click", function () {
        const subjectIndex =
            subjectsContainer.querySelectorAll(".subject-block").length;

        const subjectBlock = document.createElement("div");
        subjectBlock.className = "subject-block";

        subjectBlock.innerHTML = `
            <div class="subject-header">
                <h2>Subject ${subjectIndex + 1}</h2>
            </div>

            <div class="planner-grid">
                <div class="planner-card">
                    <label>Subject Name</label>
                    <input type="text"
                           name="subjects[${subjectIndex}][name]"
                           placeholder="Computer Networks"
                           required>
                </div>

                <div class="planner-card">
                    <label>Exam Date</label>
                    <input type="date"
                           name="subjects[${subjectIndex}][date]"
                           min="${today}"
                           required>
                </div>

                <div class="planner-card">
                    <label>Hours Per Day</label>
                    <input type="number"
                           name="subjects[${subjectIndex}][hours]"
                           placeholder="3"
                           min="1"
                           max="24"
                           required>
                </div>

                <div class="planner-card">
                    <label>Difficulty</label>
                    <select name="subjects[${subjectIndex}][difficulty]" required>
                        <option value="Easy">Easy</option>
                        <option value="Medium" selected>Medium</option>
                        <option value="Hard">Hard</option>
                    </select>
                </div>
            </div>
        `;

        subjectsContainer.appendChild(subjectBlock);
    });
});
