/* 티니핑 한글 - 오프라인 실행용 서비스 워커 */
const CACHE = 'teenieping-hangul-v5';
const CORE = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

/* 낱말·모음 소리와 캐릭터 그림까지 미리 받아 둔다
   (티니핑 인사말 ping-*.mp3 는 이제 쓰지 않으므로 받아 두지 않는다) */
const MEDIA = [
  "./audio/maze-guide.mp3",
  "./audio/syl-a.mp3",
  "./audio/syl-eo.mp3",
  "./audio/syl-eu.mp3",
  "./audio/syl-i.mp3",
  "./audio/syl-o.mp3",
  "./audio/syl-u.mp3",
  "./audio/syl-ya.mp3",
  "./audio/syl-yeo.mp3",
  "./audio/syl-yo.mp3",
  "./audio/syl-yu.mp3",
  "./audio/win-cheer.mp3",
  "./audio/word-achim.mp3",
  "./audio/word-agi.mp3",
  "./audio/word-agidwaeji.mp3",
  "./audio/word-agigom.mp3",
  "./audio/word-aiseukeurim.mp3",
  "./audio/word-amondeu.mp3",
  "./audio/word-anakonda.mp3",
  "./audio/word-apateu.mp3",
  "./audio/word-appa.mp3",
  "./audio/word-asagasak.mp3",
  "./audio/word-eobu.mp3",
  "./audio/word-eodum.mp3",
  "./audio/word-eogeumni.mp3",
  "./audio/word-eohang.mp3",
  "./audio/word-eokkae.mp3",
  "./audio/word-eomeoni.mp3",
  "./audio/word-eomuk.mp3",
  "./audio/word-eoreun.mp3",
  "./audio/word-eorini.mp3",
  "./audio/word-eorinijip.mp3",
  "./audio/word-euak.mp3",
  "./audio/word-euang.mp3",
  "./audio/word-eueung.mp3",
  "./audio/word-euigeu.mp3",
  "./audio/word-euratcha.mp3",
  "./audio/word-eureureong.mp3",
  "./audio/word-euseureuseul.mp3",
  "./audio/word-euseuseu.mp3",
  "./audio/word-eussyaeussya.mp3",
  "./audio/word-eutteum.mp3",
  "./audio/word-ibalso.mp3",
  "./audio/word-ibul.mp3",
  "./audio/word-ieopon.mp3",
  "./audio/word-ijeongpyo.mp3",
  "./audio/word-imo.mp3",
  "./audio/word-ippal.mp3",
  "./audio/word-ireum.mp3",
  "./audio/word-isa.mp3",
  "./audio/word-iseul.mp3",
  "./audio/word-iyagi.mp3",
  "./audio/word-odumak.mp3",
  "./audio/word-oi.mp3",
  "./audio/word-ojingeo.mp3",
  "./audio/word-oneul.mp3",
  "./audio/word-oppa.mp3",
  "./audio/word-orenji.mp3",
  "./audio/word-ori.mp3",
  "./audio/word-orial.mp3",
  "./audio/word-oribae.mp3",
  "./audio/word-osolgil.mp3",
  "./audio/word-ubi.mp3",
  "./audio/word-ucheguk.mp3",
  "./audio/word-uchetong.mp3",
  "./audio/word-uchiwon.mp3",
  "./audio/word-uju-in.mp3",
  "./audio/word-uju.mp3",
  "./audio/word-umocha.mp3",
  "./audio/word-umul.mp3",
  "./audio/word-uri.mp3",
  "./audio/word-uryeong.mp3",
  "./audio/word-usan.mp3",
  "./audio/word-useung.mp3",
  "./audio/word-uyu.mp3",
  "./audio/word-yachae.mp3",
  "./audio/word-yagu.mp3",
  "./audio/word-yagujang.mp3",
  "./audio/word-yagumoja.mp3",
  "./audio/word-yagyeong.mp3",
  "./audio/word-yaho.mp3",
  "./audio/word-yajasu.mp3",
  "./audio/word-yaoe.mp3",
  "./audio/word-yaong.mp3",
  "./audio/word-yasik.mp3",
  "./audio/word-yeogi.mp3",
  "./audio/word-yeohaeng.mp3",
  "./audio/word-yeoja.mp3",
  "./audio/word-yeoreum.mp3",
  "./audio/word-yeoreumbam.mp3",
  "./audio/word-yeoreumbanghak.mp3",
  "./audio/word-yeoseonsaengnim.mp3",
  "./audio/word-yeou.mp3",
  "./audio/word-yeoubi.mp3",
  "./audio/word-yeowang.mp3",
  "./audio/word-yoga.mp3",
  "./audio/word-yogoe.mp3",
  "./audio/word-yogureuteu.mp3",
  "./audio/word-yoil.mp3",
  "./audio/word-yojeong.mp3",
  "./audio/word-yori.mp3",
  "./audio/word-yorichaek.mp3",
  "./audio/word-yorisa.mp3",
  "./audio/word-yosulbong.mp3",
  "./audio/word-yoteu.mp3",
  "./audio/word-yuchaekkot.mp3",
  "./audio/word-yujacha.mp3",
  "./audio/word-yuramseon.mp3",
  "./audio/word-yuri.mp3",
  "./audio/word-yuribyeong.mp3",
  "./audio/word-yuseong.mp3",
  "./audio/word-yutyubeu.mp3",
  "./images/teeniepings/aing.webp",
  "./images/teeniepings/aja.webp",
  "./images/teeniepings/angdae.webp",
  "./images/teeniepings/ara.webp",
  "./images/teeniepings/areum.webp",
  "./images/teeniepings/aya.webp",
  "./images/teeniepings/banggeul.webp",
  "./images/teeniepings/baro.webp",
  "./images/teeniepings/bitna.webp",
  "./images/teeniepings/bukkeu.webp",
  "./images/teeniepings/candi.webp",
  "./images/teeniepings/chacha.webp",
  "./images/teeniepings/chorong.webp",
  "./images/teeniepings/dalkom.webp",
  "./images/teeniepings/ddyong.webp",
  "./images/teeniepings/diana.webp",
  "./images/teeniepings/dingdong.webp",
  "./images/teeniepings/gongju.webp",
  "./images/teeniepings/hachy.webp",
  "./images/teeniepings/hae.webp",
  "./images/teeniepings/haengun.webp",
  "./images/teeniepings/hwana.webp",
  "./images/teeniepings/ikeullip.webp",
  "./images/teeniepings/jjakjjak.webp",
  "./images/teeniepings/jjokkom.webp",
  "./images/teeniepings/joa.webp",
  "./images/teeniepings/june.webp",
  "./images/teeniepings/jureu.webp",
  "./images/teeniepings/kiki.webp",
  "./images/teeniepings/kkamppak.webp",
  "./images/teeniepings/kkangchong.webp",
  "./images/teeniepings/kkaru.webp",
  "./images/teeniepings/kkurae.webp",
  "./images/teeniepings/maka.webp",
  "./images/teeniepings/mallang.webp",
  "./images/teeniepings/matna.webp",
  "./images/teeniepings/memo.webp",
  "./images/teeniepings/mideo.webp",
  "./images/teeniepings/musyeo.webp",
  "./images/teeniepings/nabi.webp",
  "./images/teeniepings/nana.webp",
  "./images/teeniepings/orora.webp",
  "./images/teeniepings/pogeun.webp",
  "./images/teeniepings/posil.webp",
  "./images/teeniepings/ppanjjak.webp",
  "./images/teeniepings/ppodeuk.webp",
  "./images/teeniepings/pponni.webp",
  "./images/teeniepings/pposong.webp",
  "./images/teeniepings/puding.webp",
  "./images/teeniepings/rara.webp",
  "./images/teeniepings/rolli.webp",
  "./images/teeniepings/saekom.webp",
  "./images/teeniepings/sappun.webp",
  "./images/teeniepings/shasha.webp",
  "./images/teeniepings/solzzi.webp",
  "./images/teeniepings/sowon.webp",
  "./images/teeniepings/ssakssak.webp",
  "./images/teeniepings/todak.webp",
  "./images/teeniepings/wangja.webp",
  "./images/teeniepings/yaong.webp"
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) =>
      Promise.all(
        CORE.concat(MEDIA).map((u) => c.add(u).catch(() => {}))
      )
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;

  // pages: always try the network first so updates arrive, fall back to cache offline
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
        return res;
      }).catch(() => caches.match(req).then((r) => r || caches.match('./index.html')))
    );
    return;
  }

  // 소리 · 그림 · 아이콘: 캐시 먼저(오프라인에서도 바로 재생), 없으면 받아서 저장
  e.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
        return res;
      });
    })
  );
});
