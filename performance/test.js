import http from 'k6/http';

import {
    check,
    sleep
} from 'k6';

import exec from 'k6/execution';

import {
    Counter
} from 'k6/metrics';


// =====================================================
// TRUST-QA
// Sprint 3 - Step 7
// Performance testing framework
// =====================================================


// =====================================================
// 1. Workload configuration
// =====================================================

const profiles = {

    smoke: {

        vus: 1,

        iterations: 5

    },


    load: {

        vus: 10,

        duration: '2m'

    },


    stress: {

        stages: [

            ['30s', 10],

            ['1m', 25],

            ['1m', 50],

            ['30s', 0]

        ]

    },


    spike: {

        stages: [

            ['15s', 5],

            ['5s', 100],

            ['20s', 100],

            ['10s', 0]

        ]

    },


    soak: {

        vus: 5,

        duration: '15m'

    }

};


// =====================================================
// 2. Select execution mode
// =====================================================

const mode = __ENV.MODE || 'smoke';

const profile = profiles[mode];

if (!profile) {

    throw new Error(
        `Unknown performance mode: ${mode}`
    );

}


// =====================================================
// 3. Configure workload executor
// =====================================================

const scenario = profile.stages

    ? {

        executor: 'ramping-vus',

        startVUs: 0,

        stages: profile.stages.map(
            ([duration, target]) => ({

                duration,

                target

            })
        ),

        gracefulRampDown: '30s'

    }

    : {

        executor: profile.iterations
            ? 'shared-iterations'
            : 'constant-vus',

        ...profile

    };


// =====================================================
// 4. Custom business metric
// =====================================================

const completedCourses = new Counter(
    'completed_courses'
);


// =====================================================
// 5. Performance quality gates
// =====================================================

export const options = {

    scenarios: {

        courses: {

            ...scenario,

            gracefulStop: '35s'

        }

    },

    summaryTrendStats: [

        'avg',

        'med',

        'p(95)',

        'p(99)',

        'max'

    ],

    thresholds: {

        http_req_failed: [

            'rate<0.01'

        ],

        http_req_duration: [

            'p(95)<500',

            'p(99)<1000'

        ],

        checks: [

            'rate==1'

        ],

        completed_courses: [

            mode === 'smoke'
                ? 'count==5'
                : 'count>0'

        ]

    }

};


// =====================================================
// 6. Internal API endpoint
// =====================================================

const url = 'http://api:8085/api/courses';


// =====================================================
// 7. HTTP request helper
// =====================================================

function call(
    method,
    path,
    name,
    body = null
) {

    return http.request(

        method,

        url + path,

        body,

        {

            headers: {

                'Content-Type': 'application/json',

                'Accept': 'application/json'

            },

            tags: {

                name: name

            },

            redirects: 0,

            timeout: '8s'

        }

    );

}


// =====================================================
// 8. Response validation
// =====================================================

function valid(
    response,
    name,
    expectedStatus,
    expectedBody
) {

    let json;

    try {

        json = response.json();

    } catch (_) {

        json = null;

    }

    return check(

        response,

        {

            [name]: () =>

                response.status === expectedStatus

                && Boolean(json)

                && Boolean(json.id)

                && Object.keys(expectedBody).every(

                    key =>
                        json[key] === expectedBody[key]

                )

        }

    );

}


// =====================================================
// 9. Main performance workflow
// =====================================================

export default function () {

    try {

        // -------------------------------------------------
        // Generate a unique course code
        // -------------------------------------------------

        const code =
            'PERF-' + exec.scenario.iterationInTest;


        // -------------------------------------------------
        // Prepare request payload
        // -------------------------------------------------

        const body = {

            code: code,

            title: 'Road signs',

            description: 'Performance',

            durationMinutes: 45

        };


        // -------------------------------------------------
        // STEP A - Create course
        // -------------------------------------------------

        const draft = {

            ...body,

            status: 'DRAFT',

            version: 0

        };

        const createResponse = call(

            'POST',

            '',

            'create',

            JSON.stringify(body)

        );

        const created = valid(

            createResponse,

            'created',

            201,

            draft

        );

        if (!created) {

            return;

        }


        // -------------------------------------------------
        // Extract generated UUID
        // -------------------------------------------------

        const id = createResponse.json().id;

        const path =
            '/' + encodeURIComponent(id);


        // -------------------------------------------------
        // STEP B - Publish course
        // -------------------------------------------------

        const publishResponse = call(

            'PATCH',

            path + '/publish',

            'publish'

        );

        const publishedCourse = {

            ...body,

            id: id,

            status: 'PUBLISHED',

            version: 1

        };

        const published = valid(

            publishResponse,

            'published',

            200,

            publishedCourse

        );

        if (!published) {

            return;

        }


        // -------------------------------------------------
        // STEP C - Retrieve published course
        // -------------------------------------------------

        const readResponse = call(

            'GET',

            path,

            'read'

        );

        const retrieved = valid(

            readResponse,

            'read back',

            200,

            publishedCourse

        );


        // -------------------------------------------------
        // STEP D - Record successful workflow
        // -------------------------------------------------

        if (retrieved) {

            completedCourses.add(1);

        }

    } finally {

        // Simulated user think time

        sleep(1);

    }

}


// =====================================================
// 10. Automated reporting
// =====================================================

export function handleSummary(data) {

    const metrics = data.metrics;

    const result = {

        mode: mode,

        completed:
            metrics.completed_courses?.values.count || 0,

        requests:
            metrics.http_reqs?.values.count || 0,

        rps:
            metrics.http_reqs?.values.rate,

        latency_ms:
            metrics.http_req_duration?.values,

        failed:
            metrics.http_req_failed?.values.rate,

        checks:
            metrics.checks?.values.rate

    };

    const text =
        JSON.stringify(result, null, 2) + '\n';

    return {

        stdout: text,

        '/reports/result.json': text,

        '/reports/summary.json':
            JSON.stringify(data, null, 2)

    };

}