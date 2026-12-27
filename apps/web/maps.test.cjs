const parse=require('./public/maps.js')
const assert=require('node:assert/strict')
assert.deepEqual(parse('https://www.google.com/maps?q=40.99%2C29.02'),{lat:40.99,lon:29.02})
for(const url of ['https://maps.app.goo.gl/x','https://www.google.com.example.org/maps?q=40,29','https://maps.google.com/?q=91,29','https://google.com/maps/place/X/@40,29,9z'])assert.equal(parse(url),null)
