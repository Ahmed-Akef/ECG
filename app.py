from flask import Flask, render_template, jsonify, request
import processing

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/process_ecg', methods=['POST'])
def process_ecg():
    data = request.json
    fs = int(data.get('fs', 360))
    dur = int(data.get('dur', 10))
    extra_noise = float(data.get('extra_noise', 0))

    # Generate synthetic ECG
    raw_sig, t = processing.generate_synthetic_ecg(fs, dur, extra_noise)
    
    # Process
    result = processing.process_signal(raw_sig, fs)
    
    # Add raw signal and time array to result
    result['raw_sig'] = [round(float(val), 4) for val in raw_sig]
    result['t'] = [round(float(val), 4) for val in t]
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
