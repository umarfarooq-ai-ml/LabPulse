// Browser-only sandbox. No real credentials or student details go to a server.
const demoRequest = (() => {
    const key = "labpulse:demo:v1";
    let studentId, admin = false;
    const reply = (data, status = 200) => Response.json(data, {status});
    const fail = detail => reply({detail}, 400);
    function initial() {
        return {
            students: Array.from({length: 40}, (_, i) => ({
                id: i + 1, name: "Student " + (i + 1), roll_number: String(1001 + i)
            })),
            seats: Array(30).fill(null),
            next: 41
        };
    }
    function handle(url, options) {
        const {pathname: path, searchParams} = new URL(url, location.origin);
        const body = JSON.parse(options.body || "{}");
        const state = JSON.parse(localStorage.getItem(key)) || initial();
        const {students, seats} = state;
        const save = data => {
            localStorage.setItem(key, JSON.stringify(state));
            return reply(data);
        };
        const pcs = seats.map((id, i) => {
            const s = students.find(x => x.id === id);
            return {
                id: i + 1, computer_number: "PC-" + String(i + 1).padStart(2, "0"),
                status: s ? "In Use" : "Free", student_id: id,
                student_name: s?.name, student_roll_number: s?.roll_number
            };
        });
        const used = seats.filter(Boolean).length;
        const free = seats.length - used;
        if (path === "/api/computers") return reply(pcs);
        if (path === "/api/lab/summary") return reply({total: seats.length, free, in_use: used});
        if (path === "/api/students/identify") {
            const student = students.find(s => s.roll_number === body.roll_number &&
                s.name.toLowerCase() === body.name.toLowerCase());
            if (!student) return fail("For this demo, use Student 1 with roll number 1001 or Student 2 with 1002.");
            studentId = student.id;
            return reply({student, message: "Student verified successfully."});
        }
        if (path === "/api/admin/login") {
            admin = true;
            return reply({message: "Demo dashboard opened."});
        }
        if (path === "/api/admin/logout") {
            admin = false;
            return reply({ok: true});
        }
        const staff = path.startsWith("/api/admin/");
        if (staff && !admin) return fail("Open the demo admin dashboard first.");
        if (path === "/api/admin/dashboard") return reply({
            total_students: students.length, total_computers: seats.length,
            free_computers: free, computers_in_use: used
        });
        if (path === "/api/admin/students") {
            if (options.method !== "POST") return reply(students);
            if (!body.name || !body.roll_number || students.some(s => s.roll_number === body.roll_number))
                return fail("Use a new roll number and a sample name.");
            const student = {id: state.next++, name: body.name, roll_number: body.roll_number};
            students.push(student);
            return save({student});
        }
        if (path.startsWith("/api/admin/students/") && options.method === "DELETE") {
            const id = Number(path.split("/").pop());
            if (seats.includes(id)) return fail("Release this student's workstation first.");
            state.students = students.filter(s => s.id !== id);
            return save({message: "Student deleted successfully."});
        }
        const parts = path.split("/");
        const pc = pcs[Number(parts.at(-2)) - 1];
        if (!pc || !path.includes("/computers/")) return fail("Unknown workstation.");
        if (!staff && (!students.some(s => s.id === studentId) ||
            studentId !== Number(searchParams.get("student_id")))) return fail("Identify the student again.");
        if (path.endsWith("/use")) {
            if (pc.student_id || seats.includes(studentId)) return fail("This computer or student is already assigned.");
            seats[pc.id - 1] = studentId;
        } else if (path.endsWith("/release")) {
            if (!staff && pc.student_id !== studentId) return fail("This workstation is not assigned to you.");
            seats[pc.id - 1] = null;
        } else return fail("Unknown action.");
        return save({computer: pc, message: "Workstation updated."});
    }
    return async (url, options = {}) => navigator.locks.request(key, () => handle(url, options));
})();
