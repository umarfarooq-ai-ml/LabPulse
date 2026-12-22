// =========================================
// LABPULSE - FRONTEND LOGIC
// =========================================

const API = window.location.origin;


// =========================================
// GLOBAL STATE
// =========================================

let currentStudent = null;
let currentComputerId = null;
let lastKnownComputerId = null;
let studentSessionWasActive = false;

let adminLoggedIn = false;


// =========================================
// ELEMENTS
// =========================================

const studentNav = document.getElementById("studentNav");
const adminNav = document.getElementById("adminNav");

const identifySection = document.getElementById("identifySection");
const dashboardSection = document.getElementById("dashboardSection");

const adminSection = document.getElementById("adminSection");
const adminDashboard = document.getElementById("adminDashboard");

const studentForm = document.getElementById("studentForm");
const adminForm = document.getElementById("adminForm");

const identifyMessage = document.getElementById("identifyMessage");
const adminMessage = document.getElementById("adminMessage");

const computerGrid = document.getElementById("computerGrid");

const currentSession = document.getElementById("currentSession");
const currentComputer = document.getElementById("currentComputer");
const sessionStudent = document.getElementById("sessionStudent");
const releaseButton = document.getElementById("releaseButton");


// =========================================
// INITIAL LOAD
// =========================================

document.addEventListener("DOMContentLoaded", () => {
    showStudentView();
});


// =========================================
// NAVIGATION
// =========================================

studentNav.addEventListener("click", () => {

    showStudentView();

});


adminNav.addEventListener("click", () => {

    if (adminLoggedIn) {
        showAdminDashboard();
    } else {
        showAdminLogin();
    }

});


function showStudentView() {

    studentNav.classList.add("active");
    adminNav.classList.remove("active");

    identifySection.classList.remove("hidden");

    dashboardSection.classList.add("hidden");

    adminSection.classList.add("hidden");

    adminDashboard.classList.add("hidden");

}


function showAdminLogin() {

    studentNav.classList.remove("active");
    adminNav.classList.add("active");

    identifySection.classList.add("hidden");

    dashboardSection.classList.add("hidden");

    adminSection.classList.remove("hidden");

    adminDashboard.classList.add("hidden");

}


function showAdminDashboard() {

    studentNav.classList.remove("active");
    adminNav.classList.add("active");

    identifySection.classList.add("hidden");

    dashboardSection.classList.add("hidden");

    adminSection.classList.add("hidden");

    adminDashboard.classList.remove("hidden");

}


// =========================================
// MESSAGE HELPERS
// =========================================

function showMessage(element, message, type) {

    if (!element) {
        return;
    }

    element.textContent = message;

    element.className = "message";

    if (type === "success") {
        element.classList.add("success");
    }

    if (type === "error") {
        element.classList.add("error");
    }

}


function clearMessage(element) {

    if (!element) {
        return;
    }

    element.textContent = "";
    element.className = "message";

}


// =========================================
// STUDENT IDENTIFICATION
// =========================================

studentForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    clearMessage(identifyMessage);

    const name =
        document.getElementById("studentName").value.trim();

    const rollNumber =
        document.getElementById("rollNumber").value.trim();

    if (!name || !rollNumber) {

        showMessage(
            identifyMessage,
            "Please enter your name and roll number.",
            "error"
        );

        return;
    }

    const button =
        document.getElementById("continueButton");

    button.disabled = true;
    button.innerHTML = "Checking...";

    try {

        const response = await fetch(
            `${API}/api/students/identify`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    name: name,
                    roll_number: rollNumber
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.detail || "Unable to verify student."
            );
        }

        currentStudent = data.student;

        currentComputerId = null;
        lastKnownComputerId = null;
        studentSessionWasActive = false;

        showMessage(
            identifyMessage,
            data.message,
            "success"
        );

        setTimeout(() => {

            identifySection.classList.add("hidden");

            dashboardSection.classList.remove("hidden");

            loadLabData();

        }, 400);

    } catch (error) {

        showMessage(
            identifyMessage,
            error.message,
            "error"
        );

    } finally {

        button.disabled = false;

        button.innerHTML = `
            Continue
            <span>→</span>
        `;

    }

});


// =========================================
// LOAD LAB DATA
// =========================================

async function loadLabData() {

    try {

        await loadSummary();

        const computers = await loadComputers();

        updateCurrentStudentSession(computers);

    } catch (error) {

        console.error(
            "Unable to load lab data:",
            error
        );

    }

}


// =========================================
// LOAD SUMMARY
// =========================================

async function loadSummary() {

    const response = await fetch(
        `${API}/api/lab/summary`
    );

    if (!response.ok) {

        throw new Error(
            "Unable to load lab summary."
        );

    }

    const data = await response.json();

    document.getElementById(
        "totalComputers"
    ).textContent = data.total;

    document.getElementById(
        "freeComputers"
    ).textContent = data.free;

    document.getElementById(
        "inUseComputers"
    ).textContent = data.in_use;

}


// =========================================
// LOAD COMPUTERS
// =========================================

async function loadComputers() {

    const response = await fetch(
        `${API}/api/computers`
    );

    if (!response.ok) {

        throw new Error(
            "Unable to load computers."
        );

    }

    const computers = await response.json();

    renderComputers(computers);

    return computers;

}


// =========================================
// RENDER COMPUTERS
// =========================================

function renderComputers(computers) {

    computerGrid.innerHTML = "";

    computers.forEach((computer) => {

        const card =
            document.createElement("div");

        card.className =
            "computer-card " +
            (
                computer.status === "Free"
                    ? "free"
                    : "in-use"
            );

        const studentText =
            computer.student_name
                ? `${escapeHtml(computer.student_name)} • ${escapeHtml(computer.student_roll_number)}`
                : "Available now";

        if (computer.status === "Free") {

            card.innerHTML = `

                <div>

                    <div class="pc-top">

                        <div class="pc-number">
                            ${escapeHtml(
                                computer.computer_number
                            )}
                        </div>

                        <div class="pc-status">
                            FREE
                        </div>

                    </div>

                    <div class="pc-student">
                        ${studentText}
                    </div>

                </div>

                <button
                    class="use-computer-btn"
                    onclick="useComputer(${computer.id})"
                >
                    Use This Computer
                </button>

            `;

        } else {

            card.innerHTML = `

                <div>

                    <div class="pc-top">

                        <div class="pc-number">
                            ${escapeHtml(
                                computer.computer_number
                            )}
                        </div>

                        <div class="pc-status">
                            IN USE
                        </div>

                    </div>

                    <div class="pc-student">
                        ${studentText}
                    </div>

                </div>

                <button
                    class="disabled-button"
                    disabled
                >
                    Currently In Use
                </button>

            `;

        }

        computerGrid.appendChild(card);

    });

}


// =========================================
// USE COMPUTER
// =========================================

async function useComputer(computerId) {

    if (!currentStudent) {

        alert(
            "Please enter your student details first."
        );

        return;
    }

    try {

        const response = await fetch(
            `${API}/api/computers/${computerId}/use?student_id=${currentStudent.id}`,
            {
                method: "POST"
            }
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.detail || "Unable to use computer."
            );

        }

        currentComputerId = computerId;
        lastKnownComputerId = computerId;
        studentSessionWasActive = true;

        await loadLabData();

        showSessionMessage(
            `${data.computer.computer_number} is now in use.`
        );

    } catch (error) {

        alert(error.message);

        await loadLabData();

    }

}


// =========================================
// CURRENT STUDENT SESSION
// =========================================

function updateCurrentStudentSession(computers) {

    if (!currentStudent) {

        currentSession.classList.add("hidden");

        return;
    }

    const myComputer =
        computers.find(
            (computer) =>
                computer.student_id === currentStudent.id &&
                computer.status === "In Use"
        );

    // Student is currently using a PC
    if (myComputer) {

        currentComputerId = myComputer.id;
        lastKnownComputerId = myComputer.id;
        studentSessionWasActive = true;

        currentSession.classList.remove("hidden");

        currentComputer.textContent =
            `You are currently using ${myComputer.computer_number}`;

        sessionStudent.textContent =
            `${currentStudent.name} • Roll No. ${currentStudent.roll_number}`;

        return;
    }

    // Admin ended student's session
    if (
        studentSessionWasActive &&
        lastKnownComputerId !== null
    ) {

        currentComputerId = null;

        currentSession.classList.remove("hidden");

        currentComputer.textContent =
            "Your computer session was ended by admin.";

        sessionStudent.textContent =
            "Please choose another available computer.";

        studentSessionWasActive = false;
        lastKnownComputerId = null;

        return;
    }

    currentSession.classList.add("hidden");

}


// =========================================
// STUDENT RELEASE
// =========================================

releaseButton.addEventListener(
    "click",
    async () => {

        if (
            !currentStudent ||
            !currentComputerId
        ) {
            return;
        }

        releaseButton.disabled = true;
        releaseButton.textContent = "Releasing...";

        try {

            const response = await fetch(
                `${API}/api/computers/${currentComputerId}/release?student_id=${currentStudent.id}`,
                {
                    method: "POST"
                }
            );

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    "Unable to release computer."
                );

            }

            currentComputerId = null;
            lastKnownComputerId = null;
            studentSessionWasActive = false;

            currentSession.classList.add("hidden");

            await loadLabData();

        } catch (error) {

            alert(error.message);

        } finally {

            releaseButton.disabled = false;
            releaseButton.textContent =
                "Release Computer";

        }

    }
);


// =========================================
// SESSION MESSAGE
// =========================================

function showSessionMessage(message) {

    currentComputer.textContent = message;

    sessionStudent.textContent =
        `${currentStudent.name} • Roll No. ${currentStudent.roll_number}`;

    currentSession.classList.remove("hidden");

}


// =========================================
// AUTO REFRESH
// =========================================

setInterval(async () => {

    // Student live update
    if (
        !dashboardSection.classList.contains("hidden") &&
        currentStudent
    ) {

        try {

            await loadLabData();

        } catch (error) {

            console.error(error);

        }

    }

    // Admin live update
    if (
        adminLoggedIn &&
        !adminDashboard.classList.contains("hidden")
    ) {

        try {

            await loadAdminDashboard();

        } catch (error) {

            console.error(error);

        }

    }

}, 3000);


// =========================================
// ADMIN LOGIN
// =========================================

adminForm.addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        clearMessage(adminMessage);

        const email =
            document.getElementById(
                "adminEmail"
            ).value.trim();

        const password =
            document.getElementById(
                "adminPassword"
            ).value;

        try {

            const response = await fetch(
                `${API}/api/admin/login`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        email: email,
                        password: password
                    })
                }
            );

            const data =
                await response.json();

            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    "Invalid admin credentials."
                );

            }

            // IMPORTANT:
            // Mark admin as logged in.
            adminLoggedIn = true;

            // IMPORTANT:
            // Stay inside Admin section.
            showAdminDashboard();

            await loadAdminDashboard();

        } catch (error) {

            showMessage(
                adminMessage,
                error.message,
                "error"
            );

        }

    }
);


// =========================================
// ADMIN DASHBOARD
// =========================================

async function loadAdminDashboard() {

    await loadAdminStats();

    await loadAdminComputers();

    await loadAdminStudents();

}


// =========================================
// ADMIN STATS
// =========================================

async function loadAdminStats() {

    const response = await fetch(
        `${API}/api/admin/dashboard`
    );

    if (!response.ok) {

        throw new Error(
            "Unable to load admin dashboard."
        );

    }

    const data =
        await response.json();

    document.getElementById(
        "adminStudents"
    ).textContent =
        data.total_students;

    document.getElementById(
        "adminFree"
    ).textContent =
        data.free_computers;

    document.getElementById(
        "adminInUse"
    ).textContent =
        data.computers_in_use;

}


// =========================================
// ADMIN COMPUTERS
// =========================================

async function loadAdminComputers() {

    const response = await fetch(
        `${API}/api/computers`
    );

    if (!response.ok) {

        throw new Error(
            "Unable to load computers."
        );

    }

    const computers =
        await response.json();

    const table =
        document.getElementById(
            "adminComputerTable"
        );

    table.innerHTML = "";

    computers.forEach((computer) => {

        const row =
            document.createElement("tr");

        const statusClass =
            computer.status === "Free"
                ? "free"
                : "in-use";

        const studentName =
            computer.student_name
                ? escapeHtml(
                    computer.student_name
                )
                : "—";

        const rollNumber =
            computer.student_roll_number
                ? escapeHtml(
                    computer.student_roll_number
                )
                : "—";

        let action = "—";

        if (
            computer.status === "In Use"
        ) {

            action = `

                <button
                    class="admin-release"
                    onclick="adminReleaseComputer(
                        ${computer.id}
                    )"
                >
                    Force Release
                </button>

            `;

        }

        row.innerHTML = `

            <td>
                <strong>
                    ${escapeHtml(
                        computer.computer_number
                    )}
                </strong>
            </td>

            <td>

                <span
                    class="table-status ${statusClass}"
                >
                    ${escapeHtml(
                        computer.status
                    )}
                </span>

            </td>

            <td>
                ${studentName}
            </td>

            <td>
                ${rollNumber}
            </td>

            <td>
                ${action}
            </td>

        `;

        table.appendChild(row);

    });

}


// =========================================
// ADMIN FORCE RELEASE
// =========================================

async function adminReleaseComputer(
    computerId
) {

    const confirmed =
        confirm(
            "Are you sure you want to release this computer?"
        );

    if (!confirmed) {
        return;
    }

    try {

        const response =
            await fetch(
                `${API}/api/admin/computers/${computerId}/release`,
                {
                    method: "POST"
                }
            );

        const data =
            await response.json();

        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Unable to release computer."
            );

        }

        // IMPORTANT:
        // Do NOT change navigation here.
        // Admin stays on Admin Dashboard.
        adminLoggedIn = true;

        showAdminDashboard();

        await loadAdminDashboard();

    } catch (error) {

        alert(error.message);

    }

}


// =========================================
// ADMIN ADD NEW STUDENT
// =========================================

const addStudentForm =
    document.getElementById(
        "addStudentForm"
    );

const addStudentMessage =
    document.getElementById(
        "addStudentMessage"
    );

if (addStudentForm) {

    addStudentForm.addEventListener(
        "submit",
        async (event) => {

            event.preventDefault();

            clearMessage(
                addStudentMessage
            );

            const name =
                document.getElementById(
                    "newStudentName"
                ).value.trim();

            const rollNumber =
                document.getElementById(
                    "newStudentRoll"
                ).value.trim();

            if (!name || !rollNumber) {

                showMessage(
                    addStudentMessage,
                    "Student name and roll number are required.",
                    "error"
                );

                return;
            }

            const button =
                document.getElementById(
                    "addStudentButton"
                );

            button.disabled = true;
            button.innerHTML = "Adding...";

            try {

                const response =
                    await fetch(
                        `${API}/api/admin/students`,
                        {
                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                name: name,
                                roll_number: rollNumber
                            })
                        }
                    );

                const data =
                    await response.json();

                if (!response.ok) {

                    throw new Error(
                        data.detail ||
                        "Unable to add student."
                    );

                }

                showMessage(
                    addStudentMessage,
                    `${data.student.name} (Roll No. ${data.student.roll_number}) added successfully.`,
                    "success"
                );

                addStudentForm.reset();
                studentSearch.value = "";

                // Refresh count + student table
                await loadAdminDashboard();

            } catch (error) {

                showMessage(
                    addStudentMessage,
                    error.message,
                    "error"
                );

            } finally {

                button.disabled = false;

                button.innerHTML = `
                    Add Student
                    <span>+</span>
                `;

            }

        }
    );

}


// =========================================
// ADMIN STUDENTS
// =========================================

const studentSearch = document.getElementById("studentSearch");
let roster = [];

function openStudentSection(input) {
    input.closest(".admin-table-card").scrollIntoView({block: "start"});
    input.focus({preventScroll: true});
}

document.getElementById("goAdd").onclick = () =>
    openStudentSection(document.getElementById("newStudentName"));
document.getElementById("goList").onclick = () => openStudentSection(studentSearch);
studentSearch.addEventListener("input", renderRoster);

async function loadAdminStudents() {

    const response =
        await fetch(
            `${API}/api/admin/students`
        );

    if (!response.ok) {

        throw new Error(
            "Unable to load students."
        );

    }

    const data = await response.json();
    if (!adminLoggedIn) return;
    roster = data;
    renderRoster();
}

function renderRoster() {
    const query = studentSearch.value.trim().toLowerCase();
    const students = roster.filter(s => s.name.toLowerCase().includes(query) ||
        s.roll_number.toLowerCase().includes(query));
    document.getElementById("studentMatches").textContent =
        students.length + " of " + roster.length + " students";

    const table =
        document.getElementById(
            "studentTable"
        );

    table.innerHTML = "";

    students.forEach((student) => {

        const row =
            document.createElement("tr");

        row.innerHTML = `

            <td>
                ${escapeHtml(student.name)}
            </td>

            <td>
                ${escapeHtml(student.roll_number)}
            </td>

            <td>

                <button
                    class="delete-student"
                    onclick="deleteStudent(
                        ${student.id}
                    )"
                >
                    Delete
                </button>

            </td>

        `;

        table.appendChild(row);

    });

}


// =========================================
// DELETE STUDENT
// =========================================

async function deleteStudent(
    studentId
) {

    const confirmed =
        confirm(
            "Are you sure you want to delete this student?"
        );

    if (!confirmed) {
        return;
    }

    try {

        const response =
            await fetch(
                `${API}/api/admin/students/${studentId}`,
                {
                    method: "DELETE"
                }
            );

        const data =
            await response.json();

        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Unable to delete student."
            );

        }

        await loadAdminDashboard();

    } catch (error) {

        alert(error.message);

    }

}


// =========================================
// ADMIN LOGOUT
// =========================================

document.getElementById(
    "adminLogout"
).addEventListener(
    "click",
    async () => {
        const response = await fetch("/api/admin/logout", {method: "POST"});
        if (!response.ok) return;
        adminLoggedIn = false;
        roster = [];
        studentSearch.value = "";
        renderRoster();
        addStudentForm.reset();
        clearMessage(addStudentMessage);

        adminDashboard.classList.add(
            "hidden"
        );

        adminSection.classList.remove(
            "hidden"
        );

        adminForm.reset();

        clearMessage(
            adminMessage
        );

    }
);


// =========================================
// ESCAPE HTML
// =========================================

function escapeHtml(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }

    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");

}
