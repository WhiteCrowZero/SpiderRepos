// 备份原始 JSON.parse 方法
const _parse = JSON.parse;

JSON.parse = function (jsonString, reviver) {
    console.log("Hooked JSON.parse - Input:", jsonString);
    debugger; // 触发调试器

    try {
        const result = _parse.call(this, jsonString, reviver);
        console.log("Hooked JSON.parse - Output:", result);
        return result;
    } catch (error) {
        console.error("JSON.parse Error:", error);
        throw error; // 继续抛出异常，保持原有行为
    }
};
