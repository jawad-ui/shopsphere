import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 30,
  duration: '30s',
  thresholds: { http_req_failed: ['rate<0.05'] },
};

const BASE = __ENV.BASE || 'http://nginx';

export default function () {
  const r = http.get(`${BASE}/api/products?q=mouse`);   // goes to the database each time
  check(r, { 'status is 200': (res) => res.status === 200 });
  sleep(0.1);
}
