/// 学段与年级导航数据
///
/// 与线上网站 `output/` 目录下的 HTML 文件一一对应。
/// 抽屉菜单点击后，会拼接 `AppConfig.siteBaseUrl + path` 跳转。
class GradeItem {
  final String title;
  final String path;

  const GradeItem(this.title, this.path);
}

class GradeSection {
  final String title;
  final List<GradeItem> items;

  const GradeSection(this.title, this.items);
}

const List<GradeSection> gradeNav = [
  GradeSection('小学（沪教版五四制）', [
    GradeItem('一年级上册', '/小学/一年级上册-知识点.html'),
    GradeItem('一年级下册', '/小学/一年级下册-知识点.html'),
    GradeItem('二年级上册', '/小学/二年级上册-知识点.html'),
    GradeItem('二年级下册', '/小学/二年级下册-知识点.html'),
    GradeItem('三年级上册', '/小学/三年级上册-知识点.html'),
    GradeItem('三年级下册', '/小学/三年级下册-知识点.html'),
    GradeItem('四年级上下册', '/小学/四年级上下册-知识点.html'),
    GradeItem('五年级上册', '/小学/五年级上册-知识点.html'),
    GradeItem('五年级下册', '/小学/五年级下册-知识点.html'),
  ]),
  GradeSection('初中（沪教版五四制）', [
    GradeItem('六年级上册', '/初中/六年级上册-知识点.html'),
    GradeItem('六年级下册', '/初中/六年级下册-知识点.html'),
    GradeItem('七年级上册', '/初中/七年级上册-知识点.html'),
    GradeItem('七年级下册', '/初中/七年级下册-知识点.html'),
    GradeItem('八年级上册', '/初中/八年级上册-知识点.html'),
    GradeItem('八年级下册', '/初中/八年级下册-知识点.html'),
    GradeItem('九年级上册', '/初中/九年级上册-知识点.html'),
    GradeItem('九年级下册', '/初中/九年级下册-知识点.html'),
  ]),
  GradeSection('高中（人教 A 版）', [
    GradeItem('必修第一册', '/高中/必修第一册-知识点.html'),
    GradeItem('必修第二册', '/高中/必修第二册-知识点.html'),
    GradeItem('必修第三册', '/高中/必修第三册-知识点.html'),
    GradeItem('必修第四册', '/高中/必修第四册-知识点.html'),
    GradeItem('选择性必修第一册', '/高中/选择性必修第一册-知识点.html'),
    GradeItem('选择性必修第二册', '/高中/选择性必修第二册-知识点.html'),
    GradeItem('选择性必修第三册', '/高中/选择性必修第三册-知识点.html'),
  ]),
  GradeSection('大学', [
    GradeItem('高等数学（上）', '/大学/高等数学（上）-知识点.html'),
    GradeItem('高等数学（下）', '/大学/高等数学（下）-知识点.html'),
    GradeItem('线性代数', '/大学/线性代数-知识点.html'),
    GradeItem('概率论与数理统计', '/大学/概率论与数理统计-知识点.html'),
    GradeItem('运筹学', '/大学/运筹学-知识点.html'),
    GradeItem('离散数学', '/大学/离散数学-知识点.html'),
    GradeItem('常微分方程', '/大学/常微分方程-知识点.html'),
    GradeItem('复变函数', '/大学/复变函数-知识点.html'),
  ]),
];
