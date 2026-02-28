// Add Patient Form
const addPatientForm = document.getElementById('addPatientForm');
if (addPatientForm) {
    addPatientForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        const formData = new FormData(this);

        const response = await fetch('/add_patient', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        if (data.success) {
            const codeDiv = document.getElementById('patientCode');
            codeDiv.style.display = 'block';
            codeDiv.innerHTML = `✅ Patient added successfully!<br>
                                 Unique Code: <strong>${data.unique_code}</strong><br>
                                 Please save this code for future reference.`;
            addPatientForm.reset();
        }
    });
}

// Symptom Search
async function searchSymptoms() {
    const symptom = document.getElementById('symptomInput').value;
    if (!symptom) {
        alert('Please enter a symptom!');
        return;
    }

    const response = await fetch(`/symptom_search?symptom=${symptom}`);
    const results = await response.json();
    const container = document.getElementById('symptomResults');

    if (results.length === 0) {
        container.innerHTML = '<p class="no-records">No matching records found.</p>';
        return;
    }

    let html = `<table class="table">
                    <thead>
                        <tr>
                            <th>Patient</th>
                            <th>Code</th>
                            <th>Symptoms</th>
                            <th>Diagnosis</th>
                            <th>Prescription</th>
                        </tr>
                    </thead>
                    <tbody>`;

    results.forEach(r => {
        html += `<tr>
                    <td>${r.name}</td>
                    <td><span class="code-badge">${r.unique_code}</span></td>
                    <td>${r.symptoms}</td>
                    <td>${r.diagnosis}</td>
                    <td>${r.prescription}</td>
                 </tr>`;
    });

    html += '</tbody></table>';
    container.innerHTML = html;
}