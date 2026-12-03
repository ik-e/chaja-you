// R05 Viewer 연결부. Viewer는 R05가 같은 출처(/remote/viewer.js)로 제공한다(contracts/viewer.d.ts).
// grant는 마운트에 넘긴 뒤 이 모듈에 남기지 않는다. 화면을 떠나면 dispose()로 화면만 떼며 진행 중인 작업은 건드리지 않는다.

/** 같은 출처에서 Viewer 모듈을 불러온다. 없으면 null(모의 로컬에서 R05 Viewer가 아직 없는 경우). */
export async function loadViewer(importer = (u) => import(u), url = "/remote/viewer.js") {
  try {
    const mod = await importer(url);
    return typeof mod.mount === "function" ? mod : null;
  } catch {
    return null;
  }
}
