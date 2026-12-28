# 특보콘솔

기상청 특보를 5분마다 확인해 휴대폰으로 알리고, 안전보건 안내문을 만들어 주는 앱입니다.

Cloudflare의 Workers & Pages에서 이 저장소를 가져오기(Import a repository)로 연결하면 배포됩니다. 이후 저장소가 바뀌면 자동으로 다시 배포됩니다.

- 배포 후 Settings의 Variables and Secrets에 `KMA_KEY`(공공데이터포털 일반 인증키)를 Secret으로 등록합니다.
- 활용신청: 기상청_기상특보 조회서비스, 기상청_단기예보 조회서비스
- 저장소(KV)와 5분 주기 실행은 배포할 때 자동으로 설정됩니다.
