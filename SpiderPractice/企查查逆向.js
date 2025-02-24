var CryptoJS = require('crypto-js');


var AA = {
    "n": 20,
    "codes": {
        "0": "W",
        "1": "l",
        "2": "k",
        "3": "B",
        "4": "Q",
        "5": "g",
        "6": "f",
        "7": "i",
        "8": "i",
        "9": "r",
        "10": "v",
        "11": "6",
        "12": "A",
        "13": "K",
        "14": "N",
        "15": "k",
        "16": "4",
        "17": "L",
        "18": "1",
        "19": "8"
    }
};

function aa(e) {
    // e 就是网址 /api/search/searchmulti
    for (e = e.toLowerCase(), t = e + e, n = "", i = 0; i < t.length; ++i) {
        var o = t[i].charCodeAt() % AA.n;
        n += AA.codes[o]
    }
    return n
}

function hamc_sha512(text, key) {
    let res = CryptoJS.HmacSHA512(text, key).toString();
    return res.toString();
}

function get_headers_key(t, e) {
    let n = JSON.stringify(e).toLowerCase();
    return hamc_sha512(t + n, aa(t)).toLowerCase().substr(8, 20);
}


function get_headers_value(t, e) {
    let tid = '3701b55c139082c1913e9df42813b2c6';
    e = JSON.stringify(e).toLowerCase();
    return hamc_sha512(t + "pathString" + e + tid, aa(t));
}


function get_headers_params(t, e) {
    // t 为请求接口网址
    t = t.toLowerCase();
    // e 为post请求体对象
    let i = get_headers_key(t, e);
    let u = get_headers_value(t, e);
    return {
        key: i,
        value: u,
        data: JSON.stringify(e)
    }
}


// console.log(get_headers_key('/api/search/searchmulti', {
//     "searchKey": "小米",
//     "pageIndex": 2,
//     "pageSize": 20
// }));
//
// console.log(('da4728817277230574d7' === 'da4728817277230574d7'));

// console.log(get_headers_value('/api/search/searchmulti', {
//     "searchKey": "小米",
//     "pageIndex": 2,
//     "pageSize": 20
// }));
//
// console.log(('7641d5bb0607b84baa693abd36dad3e0b0e7e6cc3412a6f99d8b388f5a05bf2274a6c9ec66eb574df502ed5664f2056350c550ff129cc1caafaba2ae88319c86' === '7641d5bb0607b84baa693abd36dad3e0b0e7e6cc3412a6f99d8b388f5a05bf2274a6c9ec66eb574df502ed5664f2056350c550ff129cc1caafaba2ae88319c86'));
