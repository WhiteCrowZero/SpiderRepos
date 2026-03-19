var CryptoJS = require('crypto-js')

function md5Encrypt(data) {
    // 使用 CryptoJS 的 MD5 方法对数据进行加密
    const encryptedData = CryptoJS.MD5(data);
    // 返回加密后的结果（以十六进制字符串形式）
    return encryptedData.toString();
}


res = md5Encrypt('mode=3&oid=114018278703378&pagination_str=%7B%22offset%22%3A%22%22%7D&plat=1&seek_rpid=&type=1&web_location=1315875&wts=1739865261ea1db124af3c7062474693fa704f4ff8')
console.log(res);