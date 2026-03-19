import requests


headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
}
url = "http://www.sgcc.com.cn/html/sgcc_main/gb/xwzx/yw/index.shtml"
response = requests.get(url, headers=headers, verify=False)

print(response.text)
print(response)



cookies = {
    "PW9ydXnjjO8XS": "60elmcWwhlKOaGAfmjFbQEue6zAfGrptGArf2dkyOD4oJZtjUBG3hiiR8bs5FDvcpAhlWFw53ETfKEgcBFKLqv_a",
    "PW9ydXnjjO8XT": "0GLkDY7cQlnq2Y64iN820Iy7K47.rOGIbG4lK5W03UsRQiGm0P9FBDLVvkH4cDeDDcXeUw7KoOKY3cGHhHy07wDQIIrJivBWOAFRPqM5uvDFmw87zgyKrNQfMzcZZ7_LCADhp_KqWpZ1FP8eNkVIkrZdPvd1P3ddgZo1UHFJxAzq6P6tOjnSMaJeXkkmXWWkPUiU0jfewm0P70lmllzSz_yCjm8hVRTRbowTrvlF0OEYJXPOXsuRhL_pD0cKB0Ol28fmx9EMq1UxuDLjsJIeyrTcQXYYLV80KuFLTamxEWoxnlY24uXrze_NvSyXBCqKS4dzEmNbKGqTaWiGXqwYjEsjZqzFucceIy4CB0o_kBaV"
}
# response = requests.get(url, headers=headers, cookies=cookies, verify=False)
