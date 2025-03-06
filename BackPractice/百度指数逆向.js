global.window = global;
var loader;

!function (e) {
    function d(f) {
        if (a[f])
            return a[f].exports;
        var c = a[f] = {
            i: f,
            l: !1,
            exports: {}
        };

        // console.log('调用模块', f);
        return e[f].call(c.exports, c, c.exports, d),
            c.l = !0,
            c.exports
    }

    var f = window.webpackJsonp;
    window.webpackJsonp = function (a, n, t) {
        for (var r, o, b, i = 0, u = []; i < a.length; i++)
            o = a[i],
            c[o] && u.push(c[o][0]),
                c[o] = 0;
        for (r in n)
            Object.prototype.hasOwnProperty.call(n, r) && (e[r] = n[r]);
        for (f && f(a, n, t); u.length;)
            u.shift()();
        if (t)
            for (i = 0; i < t.length; i++)
                b = d(d.s = t[i]);
        return b
    }
    ;
    var a = {}
        , c = {
        40: 0
    };
    d.e = function (e) {
        function f() {
            r.onerror = r.onload = null,
                clearTimeout(o);
            var d = c[e];
            0 !== d && (d && d[1](new Error("Loading chunk " + e + " failed.")),
                c[e] = void 0)
        }

        var a = c[e];
        if (0 === a)
            return new Promise(function (e) {
                    e()
                }
            );
        if (a)
            return a[2];
        var n = new Promise(function (d, f) {
                a = c[e] = [d, f]
            }
        );
        a[2] = n;
        var t = document.getElementsByTagName("head")[0]
            , r = document.createElement("script");
        r.type = "text/javascript",
            r.charset = "utf-8",
            r.async = !0,
            r.timeout = 12e4,
        d.nc && r.setAttribute("nonce", d.nc),
            r.src = d.p + "static/js/" + e + "." + {
                0: "03dcefec5d7d4d570d78",
                1: "4915f85e5c0ecc49ea53",
                2: "dabd9a7240b04458da79",
                3: "30ddf9e756d22a185fda",
                4: "55b0ddf906ef0d794b3a",
                5: "6d0cad7ea9d95ed95ad3",
                6: "fba9a108bd943901bfed",
                7: "7411248f01d4c6d9865b",
                8: "b44dbeebf995dbf5c597",
                9: "9f44734c73f2bfe5914f",
                10: "17dcc1e9e7c4a215f401",
                11: "879ed1f7df1702074065",
                12: "95c9bde55f893c8d7851",
                13: "e513157860186ff3444e",
                14: "2d79ed66cb9f16dbd85a",
                15: "eb6260300ee9ed94d490",
                16: "ac3bd50f8a385e14ef79",
                17: "a47d245edcaf350dc57f",
                18: "eacfb42d7e8d829ad7dc",
                19: "5fd13fbe0068a5fe4fa2",
                20: "20f81c95473d47d3f386",
                21: "6ed4e1c5668c1cff2fb7",
                22: "00aa2957e4b5da9f9d60",
                23: "71399388f7765618177b",
                24: "8d2772b105bebe83d725",
                25: "08d89ea93588bf4e4a8e",
                26: "8af582e51796bd8de041",
                27: "10469451d73284820e2d",
                28: "f82d8d91a55e5aa382e1",
                29: "10d5c9c79981daf368af",
                30: "2c2fc202ce06deeffe20",
                31: "b8735265239db8a70bd5",
                32: "e50a1173fb1470c7ad5b",
                33: "ccb887f6d16511449206",
                34: "d585361cea3688d73e6e",
                36: "a1c44381485de7c4f50d",
                37: "3ac75e5bd8871cd072d4",
                38: "4a5640fad073cce84f5f"
            }[e] + ".js";
        var o = setTimeout(f, 12e4);
        return r.onerror = r.onload = f,
            t.appendChild(r),
            n
    }
        ,
        d.m = e,
        d.c = a,
        d.i = function (e) {
            return e
        }
        ,
        d.d = function (e, f, a) {
            d.o(e, f) || Object.defineProperty(e, f, {
                configurable: !1,
                enumerable: !0,
                get: a
            })
        }
        ,
        d.n = function (e) {
            var f = e && e.__esModule ? function () {
                        return e.default
                    }
                    : function () {
                        return e
                    }
            ;
            return d.d(f, "a", f),
                f
        }
        ,
        d.o = function (e, d) {
            return Object.prototype.hasOwnProperty.call(e, d)
        }
        ,
        d.p = "/v2/",
        d.oe = function (e) {
            throw e
        }

    loader = d;
}(
    {
        "47": function (e, t, n) {
            "use strict";

            function a(e) {
                return "[object Array]" === E.call(e)
            }

            function r(e) {
                return "[object ArrayBuffer]" === E.call(e)
            }

            function l(e) {
                return "undefined" != typeof FormData && e instanceof FormData
            }

            function o(e) {
                return "undefined" != typeof ArrayBuffer && ArrayBuffer.isView ? ArrayBuffer.isView(e) : e && e.buffer && e.buffer instanceof ArrayBuffer
            }

            function i(e) {
                return "string" == typeof e
            }

            function u(e) {
                return "number" == typeof e
            }

            function s(e) {
                return void 0 === e
            }

            function c(e) {
                return null !== e && "object" == typeof e
            }

            function f(e) {
                return "[object Date]" === E.call(e)
            }

            function d(e) {
                return "[object File]" === E.call(e)
            }

            function p(e) {
                return "[object Blob]" === E.call(e)
            }

            function v(e) {
                return "[object Function]" === E.call(e)
            }

            function h(e) {
                return c(e) && v(e.pipe)
            }

            function A(e) {
                return "undefined" != typeof URLSearchParams && e instanceof URLSearchParams
            }

            function m(e) {
                return e.replace(/^\s*/, "").replace(/\s*$/, "")
            }

            function b() {
                return ("undefined" == typeof navigator || "ReactNative" !== navigator.product) && ("undefined" != typeof window && "undefined" != typeof document)
            }

            function g(e, t) {
                if (null !== e && void 0 !== e) if ("object" == typeof e || a(e) || (e = [e]), a(e)) for (var n = 0, r = e.length; n < r; n++) t.call(null, e[n], n, e); else for (var l in e) Object.prototype.hasOwnProperty.call(e, l) && t.call(null, e[l], l, e)
            }

            function y() {
                function e(e, n) {
                    "object" == typeof t[n] && "object" == typeof e ? t[n] = y(t[n], e) : t[n] = e
                }

                for (var t = {}, n = 0, a = arguments.length; n < a; n++) g(arguments[n], e);
                return t
            }

            function _(e, t, n) {
                return g(t, function (t, a) {
                    e[a] = n && "function" == typeof t ? w(t, n) : t
                }), e
            }

            var w = n(565), M = n(1357), E = Object.prototype.toString;
            e.exports = {
                isArray: a,
                isArrayBuffer: r,
                isBuffer: M,
                isFormData: l,
                isArrayBufferView: o,
                isString: i,
                isNumber: u,
                isObject: c,
                isUndefined: s,
                isDate: f,
                isFile: d,
                isBlob: p,
                isFunction: v,
                isStream: h,
                isURLSearchParams: A,
                isStandardBrowserEnv: b,
                forEach: g,
                merge: y,
                extend: _,
                trim: m
            }
        }, "284": function (e, t, n) {
            "use strict";
            (function (t) {
                function a(e, t) {
                    !r.isUndefined(e) && r.isUndefined(e["Content-Type"]) && (e["Content-Type"] = t)
                }

                var r = n(47), l = n(881), o = {"Content-Type": "application/x-www-form-urlencoded"}, i = {
                    adapter: function () {
                        var e;
                        return "undefined" != typeof XMLHttpRequest ? e = n(561) : void 0 !== t && (e = n(561)), e
                    }(),
                    transformRequest: [function (e, t) {
                        return l(t, "Content-Type"), r.isFormData(e) || r.isArrayBuffer(e) || r.isBuffer(e) || r.isStream(e) || r.isFile(e) || r.isBlob(e) ? e : r.isArrayBufferView(e) ? e.buffer : r.isURLSearchParams(e) ? (a(t, "application/x-www-form-urlencoded;charset=utf-8"), e.toString()) : r.isObject(e) ? (a(t, "application/json;charset=utf-8"), JSON.stringify(e)) : e
                    }],
                    transformResponse: [function (e) {
                        if ("string" == typeof e) try {
                            e = JSON.parse(e)
                        } catch (e) {
                        }
                        return e
                    }],
                    timeout: 0,
                    xsrfCookieName: "XSRF-TOKEN",
                    xsrfHeaderName: "X-XSRF-TOKEN",
                    maxContentLength: -1,
                    validateStatus: function (e) {
                        return e >= 200 && e < 300
                    }
                };
                i.headers = {common: {Accept: "application/json, text/plain, */*"}}, r.forEach(["delete", "get", "head"], function (e) {
                    i.headers[e] = {}
                }), r.forEach(["post", "put", "patch"], function (e) {
                    i.headers[e] = r.merge(o)
                }), e.exports = i
            }).call(t, n(376))
        }, "376": function (e, t) {
            function n() {
                throw new Error("setTimeout has not been defined")
            }

            function a() {
                throw new Error("clearTimeout has not been defined")
            }

            function r(e) {
                if (c === setTimeout) return setTimeout(e, 0);
                if ((c === n || !c) && setTimeout) return c = setTimeout, setTimeout(e, 0);
                try {
                    return c(e, 0)
                } catch (t) {
                    try {
                        return c.call(null, e, 0)
                    } catch (t) {
                        return c.call(this, e, 0)
                    }
                }
            }

            function l(e) {
                if (f === clearTimeout) return clearTimeout(e);
                if ((f === a || !f) && clearTimeout) return f = clearTimeout, clearTimeout(e);
                try {
                    return f(e)
                } catch (t) {
                    try {
                        return f.call(null, e)
                    } catch (t) {
                        return f.call(this, e)
                    }
                }
            }

            function o() {
                h && p && (h = !1, p.length ? v = p.concat(v) : A = -1, v.length && i())
            }

            function i() {
                if (!h) {
                    var e = r(o);
                    h = !0;
                    for (var t = v.length; t;) {
                        for (p = v, v = []; ++A < t;) p && p[A].run();
                        A = -1, t = v.length
                    }
                    p = null, h = !1, l(e)
                }
            }

            function u(e, t) {
                this.fun = e, this.array = t
            }

            function s() {
            }

            var c, f, d = e.exports = {};
            !function () {
                try {
                    c = "function" == typeof setTimeout ? setTimeout : n
                } catch (e) {
                    c = n
                }
                try {
                    f = "function" == typeof clearTimeout ? clearTimeout : a
                } catch (e) {
                    f = a
                }
            }();
            var p, v = [], h = !1, A = -1;
            d.nextTick = function (e) {
                var t = new Array(arguments.length - 1);
                if (arguments.length > 1) for (var n = 1; n < arguments.length; n++) t[n - 1] = arguments[n];
                v.push(new u(e, t)), 1 !== v.length || h || r(i)
            }, u.prototype.run = function () {
                this.fun.apply(null, this.array)
            }, d.title = "browser", d.browser = !0, d.env = {}, d.argv = [], d.version = "", d.versions = {}, d.on = s, d.addListener = s, d.once = s, d.off = s, d.removeListener = s, d.removeAllListeners = s, d.emit = s, d.prependListener = s, d.prependOnceListener = s, d.listeners = function (e) {
                return []
            }, d.binding = function (e) {
                throw new Error("process.binding is not supported")
            }, d.cwd = function () {
                return "/"
            }, d.chdir = function (e) {
                throw new Error("process.chdir is not supported")
            }, d.umask = function () {
                return 0
            }
        }, "561": function (e, t, n) {
            "use strict";
            var a = n(47), r = n(873), l = n(876), o = n(882), i = n(880), u = n(564),
                s = "undefined" != typeof window && window.btoa && window.btoa.bind(window) || n(875);
            e.exports = function (e) {
                return new Promise(function (t, c) {
                    var f = e.data, d = e.headers;
                    a.isFormData(f) && delete d["Content-Type"];
                    var p = new XMLHttpRequest, v = "onreadystatechange", h = !1;
                    if ("undefined" == typeof window || !window.XDomainRequest || "withCredentials" in p || i(e.url) || (p = new window.XDomainRequest, v = "onload", h = !0, p.onprogress = function () {
                    }, p.ontimeout = function () {
                    }), e.auth) {
                        var A = e.auth.username || "", m = e.auth.password || "";
                        d.Authorization = "Basic " + s(A + ":" + m)
                    }
                    if (p.open(e.method.toUpperCase(), l(e.url, e.params, e.paramsSerializer), !0), p.timeout = e.timeout, p[v] = function () {
                        if (p && (4 === p.readyState || h) && (0 !== p.status || p.responseURL && 0 === p.responseURL.indexOf("file:"))) {
                            var n = "getAllResponseHeaders" in p ? o(p.getAllResponseHeaders()) : null,
                                a = e.responseType && "text" !== e.responseType ? p.response : p.responseText, l = {
                                    data: a,
                                    status: 1223 === p.status ? 204 : p.status,
                                    statusText: 1223 === p.status ? "No Content" : p.statusText,
                                    headers: n,
                                    config: e,
                                    request: p
                                };
                            r(t, c, l), p = null
                        }
                    }, p.onerror = function () {
                        c(u("Network Error", e, null, p)), p = null
                    }, p.ontimeout = function () {
                        c(u("timeout of " + e.timeout + "ms exceeded", e, "ECONNABORTED", p)), p = null
                    }, a.isStandardBrowserEnv()) {
                        var b = n(878),
                            g = (e.withCredentials || i(e.url)) && e.xsrfCookieName ? b.read(e.xsrfCookieName) : void 0;
                        g && (d[e.xsrfHeaderName] = g)
                    }
                    if ("setRequestHeader" in p && a.forEach(d, function (e, t) {
                        void 0 === f && "content-type" === t.toLowerCase() ? delete d[t] : p.setRequestHeader(t, e)
                    }), e.withCredentials && (p.withCredentials = !0), e.responseType) try {
                        p.responseType = e.responseType
                    } catch (t) {
                        if ("json" !== e.responseType) throw t
                    }
                    "function" == typeof e.onDownloadProgress && p.addEventListener("progress", e.onDownloadProgress), "function" == typeof e.onUploadProgress && p.upload && p.upload.addEventListener("progress", e.onUploadProgress), e.cancelToken && e.cancelToken.promise.then(function (e) {
                        p && (p.abort(), c(e), p = null)
                    }), void 0 === f && (f = null), p.send(f)
                })
            }
        }, "563": function (e, t, n) {
            "use strict";
            e.exports = function (e) {
                return !(!e || !e.__CANCEL__)
            }
        }, "564": function (e, t, n) {
            "use strict";
            var a = n(872);
            e.exports = function (e, t, n, r, l) {
                var o = new Error(e);
                return a(o, t, n, r, l)
            }
        }, "565": function (e, t, n) {
            "use strict";
            e.exports = function (e, t) {
                return function () {
                    for (var n = new Array(arguments.length), a = 0; a < n.length; a++) n[a] = arguments[a];
                    return e.apply(t, n)
                }
            }
        }, "870": function (e, t, n) {
            "use strict";

            function a() {
                this.handlers = []
            }

            var r = n(47);
            a.prototype.use = function (e, t) {
                return this.handlers.push({fulfilled: e, rejected: t}), this.handlers.length - 1
            }, a.prototype.eject = function (e) {
                this.handlers[e] && (this.handlers[e] = null)
            }, a.prototype.forEach = function (e) {
                r.forEach(this.handlers, function (t) {
                    null !== t && e(t)
                })
            }, e.exports = a
        }, "871": function (e, t, n) {
            "use strict";

            function a(e) {
                e.cancelToken && e.cancelToken.throwIfRequested()
            }

            var r = n(47), l = n(874), o = n(563), i = n(284);
            e.exports = function (e) {
                return a(e), e.headers = e.headers || {}, e.data = l(e.data, e.headers, e.transformRequest), e.headers = r.merge(e.headers.common || {}, e.headers[e.method] || {}, e.headers || {}), r.forEach(["delete", "get", "head", "post", "put", "patch", "common"], function (t) {
                    delete e.headers[t]
                }), (e.adapter || i.adapter)(e).then(function (t) {
                    return a(e), t.data = l(t.data, t.headers, e.transformResponse), t
                }, function (t) {
                    return o(t) || (a(e), t && t.response && (t.response.data = l(t.response.data, t.response.headers, e.transformResponse))), Promise.reject(t)
                })
            }
        }, "872": function (e, t, n) {
            "use strict";
            e.exports = function (e, t, n, a, r) {
                return e.config = t, n && (e.code = n), e.request = a, e.response = r, e
            }
        }, "873": function (e, t, n) {
            "use strict";
            var a = n(564);
            e.exports = function (e, t, n) {
                var r = n.config.validateStatus;
                n.status && r && !r(n.status) ? t(a("Request failed with status code " + n.status, n.config, null, n.request, n)) : e(n)
            }
        }, "874": function (e, t, n) {
            "use strict";
            var a = n(47);
            e.exports = function (e, t, n) {
                return a.forEach(n, function (n) {
                    e = n(e, t)
                }), e
            }
        }, "876": function (e, t, n) {
            "use strict";

            function a(e) {
                return encodeURIComponent(e).replace(/%40/gi, "@").replace(/%3A/gi, ":").replace(/%24/g, "$").replace(/%2C/gi, ",").replace(/%20/g, "+").replace(/%5B/gi, "[").replace(/%5D/gi, "]")
            }

            var r = n(47);
            e.exports = function (e, t, n) {
                if (!t) return e;
                var l;
                if (n) l = n(t); else if (r.isURLSearchParams(t)) l = t.toString(); else {
                    var o = [];
                    r.forEach(t, function (e, t) {
                        null !== e && void 0 !== e && (r.isArray(e) && (t += "[]"), r.isArray(e) || (e = [e]), r.forEach(e, function (e) {
                            r.isDate(e) ? e = e.toISOString() : r.isObject(e) && (e = JSON.stringify(e)), o.push(a(t) + "=" + a(e))
                        }))
                    }), l = o.join("&")
                }
                return l && (e += (-1 === e.indexOf("?") ? "?" : "&") + l), e
            }
        }, "877": function (e, t, n) {
            "use strict";
            e.exports = function (e, t) {
                return t ? e.replace(/\/+$/, "") + "/" + t.replace(/^\/+/, "") : e
            }
        }, "879": function (e, t, n) {
            "use strict";
            e.exports = function (e) {
                return /^([a-z][a-z\d\+\-\.]*:)?\/\//i.test(e)
            }
        }, "880": function (e, t, n) {
            "use strict";
            var a = n(47);
            e.exports = a.isStandardBrowserEnv() ? function () {
                function e(e) {
                    var t = e;
                    return n && (r.setAttribute("href", t), t = r.href), r.setAttribute("href", t), {
                        href: r.href,
                        protocol: r.protocol ? r.protocol.replace(/:$/, "") : "",
                        host: r.host,
                        search: r.search ? r.search.replace(/^\?/, "") : "",
                        hash: r.hash ? r.hash.replace(/^#/, "") : "",
                        hostname: r.hostname,
                        port: r.port,
                        pathname: "/" === r.pathname.charAt(0) ? r.pathname : "/" + r.pathname
                    }
                }

                var t, n = /(msie|trident)/i.test(navigator.userAgent), r = document.createElement("a");
                return t = e(window.location.href), function (n) {
                    var r = a.isString(n) ? e(n) : n;
                    return r.protocol === t.protocol && r.host === t.host
                }
            }() : function () {
                return function () {
                    return !0
                }
            }()
        }, "881": function (e, t, n) {
            "use strict";
            var a = n(47);
            e.exports = function (e, t) {
                a.forEach(e, function (n, a) {
                    a !== t && a.toUpperCase() === t.toUpperCase() && (e[t] = n, delete e[a])
                })
            }
        }, "882": function (e, t, n) {
            "use strict";
            var a = n(47);
            e.exports = function (e) {
                var t, n, r, l = {};
                return e ? (a.forEach(e.split("\n"), function (e) {
                    r = e.indexOf(":"), t = a.trim(e.substr(0, r)).toLowerCase(), n = a.trim(e.substr(r + 1)), t && (l[t] = l[t] ? l[t] + ", " + n : n)
                }), l) : l
            }
        }, "1357": function (e, t) {
            function n(e) {
                return !!e.constructor && "function" == typeof e.constructor.isBuffer && e.constructor.isBuffer(e)
            }

            function a(e) {
                return "function" == typeof e.readFloatLE && "function" == typeof e.slice && n(e.slice(0, 0))
            }

            e.exports = function (e) {
                return null != e && (n(e) || a(e) || !!e._isBuffer)
            }
        }
    }
);


var r = loader(284)
    , l = loader(47)
    , o = loader(870)
    , i = loader(871)
    , u = loader(879)
    , s = loader(877);

function test(e) {
    "string" == typeof e && (e = l.merge({
        url: arguments[0]
    }, arguments[1])),
        e = l.merge(r, this.defaults, {
            method: "get"
        }, e),
        e.method = e.method.toLowerCase(),
    e.baseURL && !u(e.url) && (e.url = s(e.baseURL, e.url));
    var t = [i, void 0]
        , n = Promise.resolve(e);

        n = n.then(t.shift(), t.shift());
    return n
}

var e = {
    "params": {
        "area": "0",
        "word": "[[{\"name\":\"python\",\"wordType\":1}]]",
        "days": 7
    },
    "method": "get",
    "url": "/api/SearchApi/index"
}
console.log(test(e));

{
    "0": "next"
}