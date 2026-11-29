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

        document.getElementById("totalTests").textContent = data.tests_run;
        document.getElementById("passedTests").textContent = data.passed;
        document.getElementById("failedTests").textContent = data.failed;
        document.getElementById("totalFindings").textContent =
            data.findings.length;

        const findingsList = document.getElementById("findingsList");
        findingsList.replaceChildren();

        data.findings.forEach(finding => {
            const item = document.createElement("div");
            item.className = "result";

            const title = document.createElement("h3");
            title.textContent = finding.title;

            const details = document.createElement("p");
            details.textContent =
                `${finding.category} | ${finding.severity} | ${finding.endpoint}`;

            const evidence = document.createElement("p");
            evidence.textContent = "Evidence: " + finding.evidence;

            const recommendation = document.createElement("p");
            recommendation.textContent =
                "Recommendation: " + finding.recommendation;

            item.append(title, details, evidence, recommendation);
            findingsList.appendChild(item);
        });

        const testsList = document.getElementById("testsList");
        testsList.replaceChildren();

        data.test_results.forEach(test => {
            const item = document.createElement("div");
            item.className = "result success";
            item.textContent =
                `${test.test} — ${test.status} (HTTP ${test.http_status})`;
            testsList.appendChild(item);
        });

        document.getElementById("summary").textContent =
            `${data.passed} of ${data.tests_run} security checks passed.`;

        status.textContent = "Assessment completed.";

    } catch (error) {
        status.textContent =
            "Could not connect to the backend. The API server must be running.";
    } finally {
        button.disabled = false;
        button.textContent = "Run Security Scan";
    }
}
