async function runScan() {
    const button = document.getElementById("scanButton");
    const status = document.getElementById("scanStatus");

    button.disabled = true;
    button.textContent = "Scanning...";
    status.textContent = "Running security checks...";

    try {
        const response = await fetch("/api/scan", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Scan request failed");
        }

        const data = await response.json();

        document.getElementById("totalTests").textContent =
            data.tests_run;

        document.getElementById("passedTests").textContent =
            data.passed;

        document.getElementById("failedTests").textContent =
            data.failed;

        document.getElementById("totalFindings").textContent =
            data.findings.length;

        const findingsList = document.getElementById("findingsList");
        findingsList.replaceChildren();

        data.findings.forEach(finding => {
            const item = document.createElement("div");
            item.className = "finding-item";

            const title = document.createElement("h3");
            title.textContent = finding.title;

            const severity = document.createElement("p");
            severity.textContent = "Severity: " + finding.severity;

            const description = document.createElement("p");
            description.textContent = finding.description;

            item.append(title, severity, description);
            findingsList.appendChild(item);
        });

        const testsList = document.getElementById("testsList");
        testsList.replaceChildren();

        data.test_results.forEach(test => {
            const item = document.createElement("p");
            item.textContent =
                test.name + " — " + test.status;
            testsList.appendChild(item);
        });

        status.textContent = "Assessment completed successfully.";
    } catch (error) {
        status.textContent =
            "Could not connect to the backend. Start the API server first.";
    } finally {
        button.disabled = false;
        button.textContent = "Run Security Scan";
    }
}