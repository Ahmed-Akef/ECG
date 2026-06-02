document.addEventListener('DOMContentLoaded', () => {
    const slider = document.getElementById('extra-noise');
    const noiseVal = document.getElementById('noise-value');
    const processBtn = document.getElementById('process-btn');
    const loading = document.getElementById('loading');
    const resultsContainer = document.getElementById('results-container');

    slider.addEventListener('input', (e) => {
        noiseVal.textContent = e.target.value;
    });

    processBtn.addEventListener('click', async () => {
        const extraNoise = slider.value;
        
        processBtn.disabled = true;
        loading.classList.remove('hidden');
        resultsContainer.classList.add('hidden');

        try {
            const response = await fetch('/api/process_ecg', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ fs: 360, dur: 10, extra_noise: parseFloat(extraNoise) })
            });

            const data = await response.json();
            
            // Update Metrics
            document.getElementById('val-snr-raw').textContent = `${data.metrics.SNR_raw} dB`;
            document.getElementById('val-snr-cln').textContent = `${data.metrics.SNR_cln} dB`;
            document.getElementById('val-snr-imp').textContent = `+${data.metrics.SNR_imp} dB`;
            
            document.getElementById('nr-bw').textContent = `-${data.metrics.NR_bw} dB`;
            document.getElementById('nr-pl').textContent = `-${data.metrics.NR_pl} dB`;
            document.getElementById('nr-emg').textContent = `-${data.metrics.NR_emg} dB`;

            // Plotly Styling Config
            const layoutConfig = {
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: '#94a3b8' },
                margin: { t: 10, r: 10, l: 50, b: 40 },
                xaxis: { gridcolor: 'rgba(255,255,255,0.1)', zerolinecolor: 'rgba(255,255,255,0.2)' },
                yaxis: { gridcolor: 'rgba(255,255,255,0.1)', zerolinecolor: 'rgba(255,255,255,0.2)' },
                legend: { orientation: 'h', y: 1.1 }
            };

            // Time Chart
            const timeRawTrace = {
                x: data.t, y: data.raw_sig,
                name: 'Raw ECG',
                line: { color: 'rgba(239, 68, 68, 0.7)', width: 1.5 }
            };
            const timeClnTrace = {
                x: data.t, y: data.filtered_sig,
                name: 'Filtered ECG',
                line: { color: '#10b981', width: 2 }
            };
            Plotly.newPlot('time-chart', [timeRawTrace, timeClnTrace], {
                ...layoutConfig,
                xaxis: { ...layoutConfig.xaxis, title: 'Time (s)' },
                yaxis: { ...layoutConfig.yaxis, title: 'Amplitude (mV)' }
            }, {responsive: true});

            // PSD Chart
            const psdRawTrace = {
                x: data.psd.fw, y: data.psd.P_raw_db,
                name: 'Raw PSD',
                line: { color: 'rgba(239, 68, 68, 0.8)', width: 1.5 }
            };
            const psdClnTrace = {
                x: data.psd.fw, y: data.psd.P_cln_db,
                name: 'Filtered PSD',
                line: { color: '#10b981', width: 2 }
            };
            Plotly.newPlot('psd-chart', [psdRawTrace, psdClnTrace], {
                ...layoutConfig,
                xaxis: { ...layoutConfig.xaxis, title: 'Frequency (Hz)', range: [0, 180] },
                yaxis: { ...layoutConfig.yaxis, title: 'Power (dB)' }
            }, {responsive: true});

            resultsContainer.classList.remove('hidden');
        } catch (error) {
            console.error('Error processing ECG:', error);
            alert('Failed to process ECG signal.');
        } finally {
            processBtn.disabled = false;
            loading.classList.add('hidden');
        }
    });

    // Automatically trigger a process on load
    processBtn.click();
});
