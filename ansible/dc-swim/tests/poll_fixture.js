// SPDX-License-Identifier: Cisco Sample Code License, Version 1.1
'use strict';

const http = require('node:http');
const counts = new Map();
const failures = new Map([
  ['stage-not-ready', ['Staging', 'stageFailed']],
  ['stage-ready', ['Ready To Install', 'stageFailed']],
  ['validate-not-ready', ['Validating', 'validateFailed']],
  ['validate-ready', ['Ready To Install', 'validateFailed']],
  ['retry-failure', ['Staging', 'stageFailed']],
]);

http.createServer((request, response) => {
  const url = new URL(request.url, 'http://127.0.0.1');
  const group = url.searchParams.get('updateGroupName');
  response.setHeader('Content-Type', 'application/json');
  if (url.pathname === '/counts') {
    response.end(JSON.stringify(Object.fromEntries(counts)));
  } else if (request.method === 'POST' && url.pathname.endsWith('/actions/stage')) {
    response.writeHead(202);
    response.end('{}');
  } else if (request.method === 'GET' && url.pathname.endsWith('/summary')) {
    const count = (counts.get(group) || 0) + 1;
    counts.set(group, count);
    const [plan, status] = count === 1
      ? ['Staging', 'stageInProgress']
      : (failures.get(group) || ['Ready To Install', group === 'validate-success' ? 'validateSuccess' : 'stageSuccess']);
    const details = group === 'pre-report'
      ? { preReportInstanceId: 'report', preUpdateReport: 'success' }
      : group === 'installed' ? { installStatus: 'success' } : { updateGroupStatus: status };
    response.end(JSON.stringify({
      softwareUpdateSummary: { updatePlanStatus: plan },
      updateGroups: [details],
    }));
  } else {
    response.writeHead(404);
    response.end('{}');
  }
}).listen(18765, '127.0.0.1');
