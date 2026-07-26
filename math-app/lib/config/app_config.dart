/// 全局应用配置
///
/// 这里集中管理 App 的名称、加载的网站地址、以及学段导航的基地址。
/// 未来若要切换数据源（例如转到自建 API），只需改这里。
class AppConfig {
  /// 线上数学网站基地址
  static const String siteBaseUrl = 'https://math.shanyiai.site';

  /// App 名称（展示在启动页、抽屉头部）
  static const String appName = '智擎数学';

  /// 启动页副标题
  static const String appTagline = '从小学到大学的数学学习助手';

  /// 首页地址
  static const String homeUrl = '$siteBaseUrl/';
}
