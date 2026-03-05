function dashboard() {
    return {
        evidence: [],
        checklists: [],
        selectedItems: [],
        checklistHtml: '',
        completedCount: 0,
        totalCount: 0,
        completionPercentage: 0,
        newChecklist: '',
        reportData: null,
        searchQuery: '',
        toastMessage: '',
        chart: null,
        routeResponse: '',
        filteredEvidence: [],
        newCollectorName: '',
        newCollectorFile: '',
        freshEvidenceCount: 0,
        staleEvidenceCount: 0,
        totalControlsCount: 0,
        availableCollectors: [],
        selectedCollector: '',

        init() {
            this.loadData();
            this.loadAuditReadiness();
            this.loadAvailableCollectors();
        },

        loadData() {
            fetch('/api/evidence')
                .then(response => {
                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }
                    return response.json();
                })
                .then(data => {
                    this.evidence = data.evidence || [];
                    this.filteredEvidence = [...this.evidence];
                })
                .catch(error => {
                    console.error('Error loading evidence:', error);
                    this.showToast('Error loading evidence data');
                });
        },

        triggerCollector(name) {
            fetch('/api/trigger_collector', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    collector_name: name || this.selectedCollector
                })
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data.error) {
                    throw new Error(data.error);
                }
                this.showToast('Collector triggered successfully!');
                this.loadData();
                this.loadAuditReadiness();
            })
            .catch(error => {
                console.error('Error triggering collector:', error);
                this.showToast(`Error triggering collector: ${error.message}`);
            });
        },

        triggerSelectedCollector() {
            if (!this.selectedCollector) {
                this.showToast('Please select a collector');
                return;
            }
            this.triggerCollector(this.selectedCollector);
        },

        loadAuditReadiness() {
            fetch('/api/audit_readiness')
                .then(response => {
                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }
                    return response.json();
                })
                .then(data => {
                    this.completionPercentage = data.audit_readiness_percentage || 0;
                    this.freshEvidenceCount = data.fresh_evidence_count || 0;
                    this.staleEvidenceCount = data.stale_evidence_count || 0;
                    this.totalControlsCount = data.total_controls || 0;
                })
                .catch(error => {
                    console.error('Error loading audit readiness:', error);
                    this.showToast('Error loading audit readiness data');
                });
        },

        loadAvailableCollectors() {
            fetch('/api/collectors')
                .then(response => {
                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }
                    return response.json();
                })
                .then(data => {
                    this.availableCollectors = data.available_collectors || [];
                    if (this.availableCollectors.length > 0 && !this.selectedCollector) {
                        this.selectedCollector = this.availableCollectors[0];
                    }
                })
                .catch(error => {
                    console.error('Error loading available collectors:', error);
                    this.showToast('Error loading available collectors');
                });
        },

        generateReport(type, format) {
            fetch('/api/reports', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ type, format })
            })
            .then(response => {
                if (format === 'html') {
                    return response.blob().then(blob => {
                        const url = window.URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `compliance_report_${new Date().toISOString().split('T')[0]}.html`;
                        document.body.appendChild(a);
                        a.click();
                        window.URL.revokeObjectURL(url);
                        document.body.removeChild(a);
                        this.showToast('Report downloaded successfully!');
                    });
                } else {
                    return response.json();
                }
            })
            .then(data => {
                if (data) {
                    this.reportData = data;
                    this.showToast('Report generated successfully!');
                }
            })
            .catch(error => {
                console.error('Error generating report:', error);
                this.showToast('Error generating report');
            });
        },

        uploadCollector() {
            const fileInput = document.getElementById('collectorFile');
            const nameInput = document.getElementById('collectorName');
            
            if (!fileInput.files[0]) {
                this.showToast('Please select a file');
                return;
            }

            const formData = new FormData();
            formData.append('file', fileInput.files[0]);
            formData.append('name', nameInput.value || fileInput.files[0].name);

            fetch('/api/upload_collector', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    throw new Error(data.error);
                }
                this.showToast('Collector uploaded successfully!');
                this.loadAvailableCollectors();
                fileInput.value = '';
                nameInput.value = '';
            })
            .catch(error => {
                console.error('Error uploading collector:', error);
                this.showToast(`Error uploading collector: ${error.message}`);
            });
        },

        showToast(message) {
            this.toastMessage = message;
            const toastEl = document.getElementById('liveToast');
            const toast = new bootstrap.Toast(toastEl);
            toast.show();
        },

        filterEvidence() {
            if (!this.searchQuery) {
                this.filteredEvidence = [...this.evidence];
            } else {
                const query = this.searchQuery.toLowerCase();
                this.filteredEvidence = this.evidence.filter(item => 
                    item.collector_name.toLowerCase().includes(query) ||
                    item.data_preview.toLowerCase().includes(query)
                );
            }
        }
    }
}
