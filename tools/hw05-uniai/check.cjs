// Run with Node 24 after npm ci --ignore-scripts --omit=optional.
// All HTTP replies and the two-page PDF are synthetic. No model is loaded.
const { createServer } = require('node:http')
const assert = require('node:assert/strict')
const { once } = require('node:events')
const { PDFDocument, StandardFonts } = require('pdf-lib')
const pdf = require('pdf2md-ts')
const { default: UniAI, ChatModelProvider, EmbedModelProvider } = require('uniai')
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1'
const seen = []
const usage = { prompt_tokens: 3, completion_tokens: 1, total_tokens: 4 }
const server = createServer(async (req, res) => {
    let raw = ''
    for await (const buf of req) raw += buf
    const body = JSON.parse(raw)
    seen.push({ method:req.method, path:req.url, body })
    const {model} = body
    res.setHeader('Content-Type','application/json')
    if (req.url === '/v1/embeddings') {
        const data = body.input.map((_,i)=>({index:i,embedding:Array.from({length:body.dimensions},(_,j)=>Number(j===i))}))
        res.end(JSON.stringify({data,model,usage:{prompt_tokens:2,total_tokens:2}}))
    } else if (req.url === '/v1/chat/completions' && body.stream) {
        res.setHeader('Content-Type','text/event-stream')
        for (const content of ['MAG','1']) {
            res.write('data: '+JSON.stringify({id:'sim',model,choices:[{delta:{content}}]})+'\n\n')
        }
        res.end('data: '+JSON.stringify({id:'sim',model,choices:[],usage})+'\n\ndata: [DONE]\n\n')
    } else if (req.url === '/v1/chat/completions') {
        res.end(JSON.stringify({model,id:'sim',choices:[{message:{role:'assistant',content:'MAG1'}}],usage}))
    } else {
        res.writeHead(404).end(JSON.stringify({error:{message:'No such mock route'}}))
    }
})
async function main() {
    server.listen(0,'127.0.0.1')
    await once(server,'listening')
    const api='http://127.0.0.1:'+server.address().port
    const client=base=>new UniAI({Other:{api:base,key:'local-fixture'}})
    const ai=client(api)
    const chat={provider:ChatModelProvider.Other,model:'mock-chat'}
    const one=await ai.chat('Which device?',{...chat,stream:false})
    assert.equal(one.content,'MAG1')
    assert.equal(one.totalTokens,4)
    assert.equal(seen[0].body.stream,false)
    assert.equal(seen[0].body.stream_options.include_usage,true)
    const reader=await ai.chat('Which device?',{...chat,stream:true})
    const chunks=[]
    // The mock fixture contains no braces inside strings. Decode adjacent JSON objects.
    let raw=''
    for await (const bytes of reader) raw+=bytes.toString()
    for(const piece of raw.match(/\{[^{}]*\}/g)||[]) chunks.push(JSON.parse(piece))
    assert.deepEqual(chunks.map(c=>c.content).filter(Boolean),['MAG','1'])
    assert.equal(chunks.at(-1).totalTokens,4)
    const vec=await ai.embedding(['page one','page two'],{provider:EmbedModelProvider.Other,model:'mock-embed'})
    assert.equal(seen[2].body.dimensions,1024)
    assert.deepEqual(vec.embedding.map(v=>v.length),[1024,1024])
    assert.equal(vec.embedding[1][1],1)
    // Reproduce the call shape used by the MaaS embedding helper (provider only).
    await ai.embedding('page one',{provider:EmbedModelProvider.Other})
    assert.equal(seen[3].body.model,'')
    assert.equal(seen[3].body.dimensions,1024)
    await assert.rejects(()=>client(api+'/v1').chat('Which device?',{...chat,stream:false}))
    assert.deepEqual(seen.map(x=>x.path),['/v1/chat/completions','/v1/chat/completions','/v1/embeddings','/v1/embeddings','/v1/v1/chat/completions'])
    assert.ok(seen.every(x=>x.method==='POST'))
    const file=await PDFDocument.create()
    const font=await file.embedFont(StandardFonts.Helvetica)
    for (const label of ['Amber 307','Teal 768']) file.addPage([300,200]).drawText(label,{x:20,y:100,size:14,font})
    const parse=pdf.default||pdf
    const pages=await parse(Buffer.from(await file.save()))
    assert.equal(pages.length,2)
    assert.ok(pages[0].includes('Amber 307')&&!pages[0].includes('Teal 768'))
    assert.ok(pages[1].includes('Teal 768')&&!pages[1].includes('Amber 307'))
    console.log('case,source,route_or_input,observed')
    console.log('chat,uniai@1.20.1,'+seen[0].path+','+one.content)
    console.log('stream,uniai@1.20.1,'+seen[1].path+','+chunks.map(c=>c.content).join(''))
    console.log('embedding,uniai@1.20.1,'+seen[2].path+',2x'+vec.embedding[0].length)
    console.log('provider_only,uniai@1.20.1,'+seen[3].path+',empty_model_1024')
    console.log('negative_control,uniai@1.20.1,'+seen[4].path+',mock_404')
    console.log('page_order,pdf2md-ts@1.1.1,synthetic_text_pdf,'+pages.length+'_pages_in_order')
}
main().catch(err=>{console.error(err.message);process.exitCode=1}).finally(()=>{server.close();server.closeAllConnections()})
