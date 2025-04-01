window = global;
window.outerWidth = 1920;
window.outerHeight = 1080;
window.devicePixelRatio = 1;
window.XMLHttpRequest = function () {};

function Storage() {}
localStorage = {};
localStorage.__proto__ = Storage.prototype;

var jd_cookie;
jd_cookie =
  "shshshfpa=b1d31fbf-200c-56be-804b-8a469ce20edc-1735640743; shshshfpx=b1d31fbf-200c-56be-804b-8a469ce20edc-1735640743; __jdv=209449046|direct|-|none|-|1742111547132; TrackID=1EihIgxc8J1Tdg_3BLmucYGIODJZNx0CcS3zak4kpZ1Odnf1jbqqM9zCYgH3Z112CPhPRRpaVKW8oX0QxMDRnUqdPrA1mAMb9Zn3az9i22yYZd4DB2YTPWhGXQS2Z6YSI; pinId=9VUrmW40GXjVTiQyTtTRhA; pin=jd_JRJMmTxICypu; unick=jd_9tgtr03pe9m5gh; _tp=keEMP%2FE%2Fau3wZMvOUwHmkQ%3D%3D; areaId=3; ipLoc-djd=3-51045-0-0; PCSYCityID=CN_120000_120100_0; 3AB9D23F7A4B3C9B=LZEMDRXMJJZV44ETVPIEVUH7FNKBCMXZ5W54WJOJH4PP3ZDXGCYC2IZKOPQITHLLXWZ6YXXRCDRRPVNS553KBXHBUI; __jda=209449046.17356407423201515713180.1735640742.1742227485.1742353435.8; __jdc=209449046; 3AB9D23F7A4B3CSS=jdd03LZEMDRXMJJZV44ETVPIEVUH7FNKBCMXZ5W54WJOJH4PP3ZDXGCYC2IZKOPQITHLLXWZ6YXXRCDRRPVNS553KBXHBUIAAAAMVVRNX6LAAAAAACLOUIKF4NQ4PMEX; login=true; sidebarStatus=0; MMsgIdjd_JRJMmTxICypu=20077708; shshshfpb=BApXSWw9Tr_BAJbGv0ku4CjKC4zEnJL8GBnclAGxt9xJ1MhT9boG2; sdtoken=AAbEsBpEIOVjqTAKCQtvQu175atyAZYGVlSruFaqcR4uGokAuBrdSP9-TnxgI8B8HDpyLB9gjIar13Qk5rAfLcCc3pKErU4H72SGjavor3xQqwKL1rbNqslydgWO1B5ByPhgFomCfQInNBc";
_canvas = {};
_script = {};

function HTMLDocument() {}
document = {
  createElement: function (ele) {
    console.log("document createElement:::", ele);
    if (ele == "canvas") {
      return _canvas;
    }
    if (ele == "script") {
      return _script;
    }
  },
  querySelector: function (ele) {
    console.log("document querySelector:::", ele);
  },
  createEvent: function (ele) {
    console.log("document createEvent:::", ele);
  },
  getElementsByTagName: function (ele) {
    console.log("document getElementsByTagName:::", ele);
    if (ele == "head") {
      return {};
    }
  },
  documentElement: {},
  cookie: jd_cookie,
  all: {},
  body: {},
  head: {},
};
document.__proto__ = HTMLDocument.prototype;

function Navigator() {}
navigator = {
  appCodeName: "Mozilla",
  appName: "Netscape",
  appVersion:
    "5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
  userAgent:
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
  referrer: "",
  languages: ["zh-CN", "en", "en-GB", "en-US"],
  platform: "Win32",
};
navigator.__proto__ = Navigator.prototype;

function Location() {}
location = {
  ancestorOrigins: {},
  href: "https://union.jd.com/proManager/index",
  origin: "https://union.jd.com",
  protocol: "https:",
  host: "union.jd.com",
  hostname: "union.jd.com",
  port: "",
  pathname: "/proManager/index",
  search: "",
  hash: "",
};

function Screen() {}
screen = {
  height: 1080,
  width: 1920,
};

////////////////////////////////////////////////////////////////////////////

function getEnvs(proxyObjs) {
  for (let i = 0; i < proxyObjs.length; i++) {
    const handler = `{
      get: function(target, property, receiver) {
        console.log("方法:", "get  ", "对象:", "${proxyObjs[i]}", "  属性:", property, "  属性类型：", typeof property, ", 属性值：", target[property], ", 属性值类型：", typeof target[property]);
        return target[property];
      },
      set: function(target, property, value, receiver) {
        console.log("方法:", "set  ", "对象:", "${proxyObjs[i]}", "  属性:", property, "  属性类型：", typeof property, ", 属性值：", value, ", 属性值类型：", typeof target[property]);
        return Reflect.set(...arguments);
      }
    }`;
    eval(`try {
            ${proxyObjs[i]};
            ${proxyObjs[i]} = new Proxy(${proxyObjs[i]}, ${handler});
        } catch (e) {
            ${proxyObjs[i]} = {};
            ${proxyObjs[i]} = new Proxy(${proxyObjs[i]}, ${handler});
        }`);
  }
}

////////////////////////////////////////////////////////////////////////////

proxyObjs = [
  "window",
  "document",
  "location",
  "navigator",
  "history",
  "screen",
];
getEnvs(proxyObjs);
