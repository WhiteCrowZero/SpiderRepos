function Jt(t) {
    return btoa(t);
}

function o(n) {
    return String.fromCharCode(n);
}

function Qt(a, d) {
    let e = a.length;   // 95
    let r = d.length;   // 直接令 r=15 也可以，毕竟 d 是定值

    for (let i = 0; i < e; i++) {
        var charCode = a[i].charCodeAt(0) ^ d[(i + 10) % r].charCodeAt(0);
        a[i] = o(charCode)
        // console.log(a[i])
    }
    return a.join('')
}

function _get_s(cookie) {
    // // 与 cookie 相关，未完成
    // var n = new R[M5]('(^| )' + "syncd" + '=([^;]*)(;|$)');
    // s = (n = cookie.match(n)) ? unescape(n[2]) : $
    // return s
}

function get_a(a, s, time_stamp) {
    // 传入的 a 是其余请求参数组成的数组
    a = a.sort().join('');
    console.log(a);
    a = Jt(a);
    r = time_stamp - (s || 0) - 1661224081041;
    a += '@#' + '/rank/offline' + ('@#' + r) + ('@#' + 3);
    return a
}

function get_analysis(params) {
    let a = params.a || []
    let s = params.s || undefined
    let time_stamp = params.time_stamp
    let cookie = params.cookie || undefined
    if (cookie) {
        s = _get_s(cookie);
    }

    a = get_a(a, s, time_stamp);
    a = a.split('');
    let d = 'xyz517cda96efgh';
    analysis = Jt(Qt(a, d));
    return analysis
}

// 测试代码
//
// var a = ["cn", "2025-02-08_2025-02-08", "2025-02-08", "36", 4, 3, "2025-02-08", 3]
// var time_stamp = 77842929490
// a = get_a(a, 7808, time_stamp)
// console.log(a)
// console.log(a === 'MjAyNS0wMi0wODIwMjUtMDItMDgyMDI1LTAyLTA4XzIwMjUtMDItMDgzMzM2NGNu@#/rank/offline@#77842929490@#3')
//
// a = a.split('')
// var d = 'xyz517cda96efgh'
// var res = Qt(a, d)
// res = Jt(res)
// console.log(res);
// console.log(res === 'ew8nHiYrSQ14WAcUKyVwQSgMMhw1PTNBfHMEHSx9f1QqMykBNS50BW8ZLRZ0XDASKiwxDTdxVk0uHiwLeCIoEihbVghUX1xMCwdfWgwIAihbTk0NBQVaVlgND1UmRFs=');
