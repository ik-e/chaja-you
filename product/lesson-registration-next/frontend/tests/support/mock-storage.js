// 계약의 업로드 주소는 https라서 모의 서버가 직접 받을 수 없다. 이 주소만 같은 출처의 대역으로 돌린다.
const { open } = XMLHttpRequest.prototype;
XMLHttpRequest.prototype.open = function (method, url, ...rest) { return open.call(this, method, String(url).startsWith('https://storage.mock.example/') ? '/__storage/upload' : url, ...rest); };
