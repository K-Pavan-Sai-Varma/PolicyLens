import test from 'node:test'
import assert from 'node:assert/strict'
import {apiOrigin, sourceLinks, parseReply, errorMessage} from '../src/api.js'

test('only API origins without embedded credentials or paths', () => {
  assert.equal(apiOrigin('https://local.test/'), 'https://local.test')
  for (const url of ['file:///','https://a@local.test','https://local.test/path'])
    assert.throws(() => apiOrigin(url))
})

test('PDF paths and page must agree with citation metadata', () => {
  const c = {document_id:'AGT-01', page:2, url:'/api/policies/AGT-01#page=2',
    download_url:'/api/policies/AGT-01/download'}
  assert.ok(sourceLinks(c).view.endsWith(c.url))
  for (const change of [{page:1},{url:'https://example.org'},{download_url:'//example.org'},{document_id:'../'}])
    assert.throws(() => sourceLinks({...c,...change}))
})

test('fail closed on malformed responses', () => {
  const reply = {answer:'Test', citations:[]}
  for (const status of ['answer','clarify','unknown'])
    assert.throws(() => parseReply({...reply,status}))
  for (const status of ['refuse','insufficient'])
    assert.equal(parseReply({...reply,status}).follow,null)
})

test('explain service limits without claiming a specific outage cause', () => {
  assert.match(errorMessage(429),/Too many/)
  assert.match(errorMessage(503,'generation_unavailable'),/temporarily unavailable/)
  assert.match(errorMessage(503,'quota_exhausted'),/answer limit/)
  assert.match(errorMessage(503,'not_ready'),/still starting/)
  assert.match(errorMessage(503),/temporarily unavailable/)
  assert.match(errorMessage(409),/expired/)
})
