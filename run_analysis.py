import argparse,json,time
from pathlib import Path
from analyzer import analyze,preprocess

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='data/demo_conversations.json');ap.add_argument('--model',default='llama3.2:3b');ap.add_argument('--url',default='http://localhost:11434');ap.add_argument('--limit',type=int,default=0);args=ap.parse_args()
    rows=preprocess(json.loads(Path(args.input).read_text(encoding='utf-8')))
    if args.limit>0:rows=rows[:args.limit]
    out=Path('outputs');out.mkdir(exist_ok=True)
    results=[];logs=[];errors=[]
    for i,row in enumerate(rows,1):
        try:
            result,log=analyze(row,args.model,args.url);results.append(result);logs.append(log);print(f'[{i}/{len(rows)}] {row["conversation_id"]}: OK',flush=True)
        except Exception as exc:
            errors.append({'conversation_id':row['conversation_id'],'error':str(exc)});print(f'[{i}/{len(rows)}] {row["conversation_id"]}: ERROR {exc}',flush=True)
        (out/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
        (out/'model_prompts_and_responses.json').write_text(json.dumps(logs,indent=2,ensure_ascii=False),encoding='utf-8')
        (out/'errors.json').write_text(json.dumps(errors,indent=2),encoding='utf-8')
    print(f'Completed: {len(results)} success, {len(errors)} errors. Outputs in outputs/')
if __name__=='__main__':main()
