var CryptoJS = require('crypto-js');


// 标准的 md5 算法
function S(t, e) {
    let text = `client=fanyideskweb&mysticTime=${t}&product=webfanyi&key=${e}`
    console.log(text);
    var hash = CryptoJS.MD5(text); // 计算 MD5 哈希值，返回 CryptoJS.lib.WordArray 类型
    return hash.toString(CryptoJS.enc.Hex); // 将结果转换为十六进制字符串
}

// 获取请求的 sign 标签
function get_sign() {
    const a = (new Date).getTime();
    const e = 'Vy4EQ1uwPkUoqvcP1nIu6WiAjxFeA3Yq';
    return {
        mysticTime: a,
        sign: S(a, e),
    }
}

// console.log(get_sign());

////////////////////////////////////////////////////////////////////////////////////////////////////////////////////
const crypto = require("crypto");

function getMD5Hash(text) {
    const hash = crypto.createHash("md5"); // 创建 MD5 哈希对象
    hash.update(text); // 更新哈希对象，传入要加密的字符串
    const digest = hash.digest(); // 返回原始字节数据（16字节的 Buffer）
    return digest;
}


// 解析响应数据，AES 解密函数
function get_decrypted_response(encryptedText) {
    const a = 'ydsecret://query/iv/C@lZe2YzHtZ2CYgaXKSVfsb7Y4QWHjITPPZ0nQp87fBeJ!Iv6v^6fvi2WN@bYpJ4';
    const t = 'ydsecret://query/key/B*RGygVywfNBwpmBaZg*WT7SIOUP2T0C9WHMZN39j^DAdaZhAnxvGcCY6VYFwnHl';
    let iv = getMD5Hash(a), secretKey = getMD5Hash(t);
    const decipher = crypto.createDecipheriv('aes-128-cbc', secretKey, Buffer.from(iv, 'base64')); // 使用相同的密钥和 IV
    let decrypted = decipher.update(encryptedText, 'base64', 'utf8'); // 解密文本并返回 UTF-8 字符串
    decrypted += decipher.final('utf8'); // 完成解密并返回最终结果
    return decrypted;
}

// var o = 'Z21kD9ZK1ke6ugku2ccWu4n6eLnvoDT0YgGi0y3g-v0B9sYqg8L9D6UERNozYOHqDrKeuFle4pXJoCfc2BT7mC1YcBBcgFZmlBLzvW81q7CcmjCSgYZ6jBK-G5Breyiwo8MAt1bw4nd2qjOMj646nm2rEuwygQPW0D5ZROhDhYb8UXO_uwOnjfZ7iIq9vtBeSPrbHOBLncWxIQfgHzE3HVeMvXdL3iBVfTO-YKuX83Vlpe40CItXluL6CKsAuQz9mfnh9OKKCpUmxcQMgcLCbbWzZIGUax2QaCn2m_FtKkicxEEziYgpNq9ijAsaB8K1-jqG8MGEW5ODZ8vG50rXSeuxKGtU41ShqIzagKqvjN9zKXA0dNzvtnVYpT25y7newPy5Wy5Krwtm___EXxAS_xlLGoK1olFr7GtEurvjmFMvq1-K-RjFt-BqCoC7-P3TiFaX8lM88IctnU4y0H_AlFCetFjApugtSn7XS6Xnif87azcLXsP5CwztCTCaqKNJSgcs1jfl4RvtxZFlkq3jUSbQgx3taDIL8ZNj11ZaGpFAb2_ar5x61Cj0NO6B5k5dCKAMpimACyUr1Io4eoXJgAPFAjujeJQduScEtm0CMB8bFoDKQoiMN0QWOdfuvv_nzD76gdAMT3ABcgWct2UQ0fGysTcuguGJ9Ke4JwN8I15Na8WsxtJfmHi7cHndXG8ai6t2AT7UHbnGtPvx0KFtv21oqrPJljvwEnbsraFcQpw=';
// o = get_decrypted_response(o)
// console.log(o)

