App({
  globalData: {
    memberId: '',
    verificationStatus: 'unsubmitted' as string,
  },
  onLaunch() {
    // 真实实现里在这里换 code 换 session；契约测试不覆盖登录链路。
  },
});
