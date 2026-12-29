import test from 'node:test'
import assert from 'node:assert/strict'
import {call} from './client.js'
test('generation uses same origin and stable key',async()=>{
 global.fetch=async (url,options)=>{
 assert.equal(url,'/api/generate')
 assert.equal(options.headers['Idempotency-Key'],'test')
 return Response.json({id:'a'})
 }
 assert.equal((await call('generate',{},'test')).id,'a')
})
