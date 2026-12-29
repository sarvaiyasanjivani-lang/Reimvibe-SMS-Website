// Dashboard API
async function loadDashboard() {

    const response = await fetch("/api/dashboard");
    const data = await response.json();

    document.getElementById("totalFees").innerText =
        "₹" + data.total_fees;

    document.getElementById("collectedFees").innerText =
        "₹" + data.collected_fees;

    document.getElementById("pendingFees").innerText =
        "₹" + data.pending_fees;

    document.getElementById("totalStudents").innerText =
        data.total_students;
}


// GET API
async function loadFees() {

    const response = await fetch("/api/fees");
    const records = await response.json();

    const table = document.getElementById("feesTable");

    table.innerHTML = "";

    records.forEach(student => {

        const row = document.createElement("tr");

        [
            student.student_name,
            student.student_class,
            "₹" + student.total_fee,
            "₹" + student.paid_fee,
            "₹" + student.pending_fee
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        table.appendChild(row);
    });
}


// POST API
document.getElementById("feesForm")
.addEventListener("submit", async function(event) {

    event.preventDefault();

    const data = {

        student_name:
            document.getElementById("studentName").value,

        student_class:
            document.getElementById("studentClass").value,

        total_fee:
            Number(document.getElementById("totalFee").value),

        paid_fee:
            Number(document.getElementById("paidFee").value)

    };

    try {

        const response = await fetch("/api/fees", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(data)

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error);
        }

        document.getElementById("message").innerText =
            result.message;

        this.reset();

        await loadDashboard();
        await loadFees();

    } catch (error) {

        document.getElementById("message").innerText =
            error.message;

    }

});


// Initial Data Loading
loadDashboard();
loadFees();
