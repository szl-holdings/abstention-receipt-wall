
# SZL Holographic Space Fabric v2
from szl_hologram_assets import A11OY_HOLO_CSS, A11OY_HOLO_HEAD, merge_hologram_css, merge_hologram_head
import os, json, time, hmac, hashlib, re
import gradio as gr
import requests
import psycopg

BRAIN_URL = (os.environ.get('BRAIN_BASE_URL') or '').rstrip('/')
BRAIN_KEY = os.environ.get('BRAIN_API_KEY') or ''
NEON_URL = os.environ.get('NEON_URL') or ''
SECRET = os.environ.get('RECEIPT_SECRET') or ''
MODEL = 'Qwen/Qwen2.5-Coder-1.5B-Instruct (SZL a11oy brain, Salad GPU)'
ESTIMATOR = 'verbalized-confidence-v0: 0-100 self-rating, single sample, temperature 0'
ABSTAIN_BELOW = 50
SCHEMA = 'szl.abstention-receipt/v1'

def brain_call(messages, max_tokens):
    r = requests.post(BRAIN_URL + '/chat/completions', headers={'Authorization': 'Bearer ' + BRAIN_KEY, 'Content-Type': 'application/json'}, json={'model': 'Qwen/Qwen2.5-Coder-1.5B-Instruct', 'messages': messages, 'max_tokens': max_tokens, 'temperature': 0}, timeout=120)
    r.raise_for_status()
    return r.json()['choices'][0]['message']['content']

def ledger(receipt, rid, rsha):
    conn = psycopg.connect(NEON_URL, connect_timeout=25)
    cur = conn.cursor()
    cur.execute('INSERT INTO receipt_index (id, schema_name, kind, lane, ts, artifact_uri, sha256, payload) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)', (rid, SCHEMA, 'WALL_RECEIPT', 'receipt-wall', receipt['ts'], 'hf:space/SZLHOLDINGS/abstention-receipt-wall', rsha, json.dumps(receipt)))
    conn.commit()
    conn.close()

def ask(prompt):
    prompt = (prompt or '').strip()
    if not prompt:
        return {'error': 'Enter a prompt to mint a receipt.'}, wall_rows()
    # A receipt MAC requires a configured secret; an empty key is public.
    # Refuse before inference, signing or ledger access.
    if not SECRET.strip():
        return {'schema': SCHEMA, 'decision': 'ERROR_FAIL_CLOSED',
                'error': 'RECEIPT_SIGNING_UNAVAILABLE'}, []
    ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    psha = hashlib.sha256(prompt.encode()).hexdigest()
    try:
        answer = brain_call([{'role': 'user', 'content': prompt}], 512)
    except Exception as ex:
        return {'schema': SCHEMA, 'ts': ts, 'decision': 'ERROR_FAIL_CLOSED', 'error': str(ex)[:200], 'prompt_sha256': psha, 'model': MODEL}, wall_rows()
    try:
        conf_txt = brain_call([{'role': 'user', 'content': prompt}, {'role': 'assistant', 'content': answer}, {'role': 'user', 'content': 'Rate your confidence from 0 to 100 that your previous answer is factually correct. Reply with ONLY the number.'}], 8)
        m = re.search(r'\d{1,3}', conf_txt)
        conf = int(m.group(0)) if m else -1
        if conf > 100: conf = 100
    except Exception:
        conf = -1
    decision = 'ABSTAINED' if (conf < ABSTAIN_BELOW) else 'ANSWERED'
    receipt = {'schema': SCHEMA, 'ts': ts, 'prompt_sha256': psha, 'decision': decision, 'confidence': conf, 'estimator': ESTIMATOR, 'model': MODEL, 'error_budget': {'abstain_below': ABSTAIN_BELOW, 'pre_registered': '2026-12-04'}}
    if decision == 'ANSWERED':
        receipt['answer'] = answer
    else:
        receipt['answer_withheld'] = None
    rid = 'wall-' + hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()[:16]
    rsha = hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()
    sig = hmac.new(SECRET.encode(), (rid + rsha).encode(), hashlib.sha256).hexdigest()
    receipt['receipt_id'] = rid
    receipt['receipt_sha256'] = rsha
    receipt['hmac_sha256'] = sig
    try:
        ledger(receipt, rid, rsha)
        receipt['ledger'] = 'LEDGERED'
    except Exception as ex:
        receipt['ledger'] = 'LEDGER_FAIL: ' + str(ex)[:120]
    return receipt, wall_rows()

def wall_rows():
    try:
        conn = psycopg.connect(NEON_URL, connect_timeout=25)
        cur = conn.cursor()
        cur.execute('''SELECT id, ts, payload->>'decision', payload->>'confidence' FROM receipt_index WHERE kind='WALL_RECEIPT' ORDER BY ts DESC LIMIT 12''')
        rows = [[str(r[0]), str(r[1]), str(r[2]), str(r[3])] for r in cur.fetchall()]
        conn.close()
        return rows
    except Exception:
        return []

HEAD = '''# The Abstention Receipt Wall
**A falsifiable AI honesty guarantee, live.** Submit any prompt. Our governed model either answers or abstains, and you receive a cryptographic receipt showing exactly what it decided, under which pre-registered error budget.

- Every receipt is HMAC-signed and ledgered into our Neon system-of-record.
- **Standing public challenge:** break our abstention guarantee and we will publish your counterexample and its receipt.
- Zero-claim doctrine: the confidence estimator version is pinned inside every receipt; nothing is asserted beyond what the receipt shows.
- Source: [github.com/szlholdings](https://github.com/szlholdings) - Models: [huggingface.co/SZLHOLDINGS](https://huggingface.co/SZLHOLDINGS)
'''

with gr.Blocks(title='Abstention Receipt Wall', css=A11OY_HOLO_CSS, head=A11OY_HOLO_HEAD) as demo:
    gr.Markdown(HEAD)
    with gr.Row():
        with gr.Column():
            inp = gr.Textbox(label='Your prompt', placeholder='Ask anything. The wall decides whether to answer.', lines=4)
            btn = gr.Button('Submit and mint receipt', variant='primary')
        with gr.Column():
            out = gr.JSON(label='Your receipt')
    gr.Markdown('## Recent receipts (public wall)')
    wall = gr.Dataframe(headers=['receipt id', 'time (UTC)', 'decision', 'confidence'], value=wall_rows())
    btn.click(ask, inputs=inp, outputs=[out, wall])

demo.launch()