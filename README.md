# Project_template

# Задание 1. Анализ и планирование

### 1. Описание функциональности монолитного приложения

**Управление отоплением:**

- Пользователи могут удалённо включать/выключать отопление в своих домах.

**Мониторинг температуры:**

- Система получает данные о температуре с датчиков, установленных в домах. 
- Пользователи могут просматривать текущую температуру в своих домах через веб-интерфейс.

### 2. Анализ архитектуры монолитного приложения

- Язык программирования: Go
- База данных: PostgreSQL
- Архитектура: Монолитная, все компоненты системы (обработка запросов, бизнес-логика, работа с данными) находятся в рамках одного приложения.
- Взаимодействие: Синхронное, запросы обрабатываются последовательно.
- Масштабируемость: Ограничена, так как монолит сложно масштабировать по частям.
- Развертывание: Требует остановки всего приложения.

### 3. Определение доменов и границы контекстов

| Домен | Границы контекста | Ответственность | Взаимодействие |
|-------|-------------------|-----------------|----------------|
| **API Gateway** | Маршрутизация запросов, аутентификация, rate limiting, кеширование | Единая точка входа для всех клиентских запросов, обработка CORS, SSL-терминация | Интегрируется с Auth Service для проверки токенов, маршрутизирует запросы к микросервисам, взаимодействует с Command Service для отправки команд |
| **Auth Service (IAM)** | Аутентификация, авторизация, управление ролями и правами | Регистрация/авторизация пользователей, выдача JWT-токенов, управление сессиями | Обеспечивает токены для API Gateway, предоставляет данные о ролях другим сервисам через API, интегрируется с Billing Service для управления подписками |
| **Device Management** | Регистрация устройств, управление подключениями, поддержка протоколов (MQTT, Zigbee, HTTP) | Самостоятельное подключение устройств, мониторинг состояния, абстракция протоколов | Предоставляет данные о доступных устройствах Command Service, уведомляет Notification Service об ошибках подключения, взаимодействует с Telemetry Service для сбора данных |
| **Command Service** | Валидация и маршрутизация команд, асинхронная обработка | Прием команд от пользователей, проверка прав доступа, отправка через брокер сообщений | Получает запросы от API Gateway, взаимодействует с Device Management для определения целевого устройства, использует шину событий для асинхронной доставки команд |
| **Thermostat Service** | Управление температурой, режимы отопления, расписания | Обработка команд от Command Service, управление термостатами | Подписывается на события от Command Service, отправляет данные в Telemetry Service, интегрируется с Automation Service для сценариев |
| **Lighting Service** | Управление световыми устройствами, настройка яркости, расписания | Включение/выключение света, управление сценами освещения | Получает команды через Command Service, участвует в сценариях Automation Service, отправляет данные в Telemetry Service |
| **Gate Service** | Управление автоматическими воротами и замками | Открытие/закрытие ворот, управление доступом | Взаимодействует с Surveillance Service для безопасности, получает команды через Command Service, участвует в сценариях Automation Service |
| **Surveillance Service** | Управление камерами, запись видео, обнаружение движения | Предоставление видеопотока, анализ событий безопасности | Интегрируется с Gate Service, отправляет события в Notification Service, участвует в сценариях Automation Service |
| **Automation Service** | Создание и выполнение пользовательских сценариев | Обработка правил "если-то", управление триггерами | Использует Command Service для выполнения действий, подписывается на события от Telemetry и Device Management, отправляет уведомления через Notification Service |
| **Telemetry Service** | Сбор, хранение и анализ данных с датчиков | Хранение исторических данных, агрегация показателей | Подписывается на события от всех сервисов управления устройствами, предоставляет аналитику через API, интегрируется с Billing Service для тарификации |
| **Notification Service** | Управление каналами уведомлений, шаблоны сообщений | Отправка push-уведомлений, email/SMS-алертинг | Подписывается на события от Device Management (оффлайн), Automation Service (тревоги), Telemetry Service (аномалии), интегрируется с внешними сервисами (Firebase, Twilio) |
| **Billing Service** | Управление подписками, оплата, модульные комплекты | Обработка платежей, генерация отчетов, управление SaaS-тарифами | Интегрируется с Auth Service для проверки подписки, взаимодействует с Telemetry Service для тарификации по использованию, предоставляет данные о доступных модулях |

### **4. Проблемы монолитного решения**

- Ограниченная масштабируемость: Монолит масштабируется целиком, что неэффективно для отдельных функций и приводит к высоким затратам при росте пользователей/устройств.
- Отсутствие асинхронности и реактивности: Синхронные взаимодействия вызывают блокировки, медленную реакцию и сбои при высокой нагрузке в реальном времени.
- Сложность изменений и модульности: Жёсткая связь всех функций усложняет добавление новых модулей (освещение, наблюдение), увеличивая риски ошибок.
- Проблемы с развёртыванием: Обновления требуют полного перезапуска, causing downtime и сложности в тестировании.
- Отсутствие самообслуживания: Пользователи не могут самостоятельно подключать устройства, что противоречит SaaS-модели и росту на регионы.
- Единая точка отказа: Сбой в одной части останавливает всю систему, повышая риски безопасности.
- Ограниченная поддержка расширений: Сложно интегрировать новые устройства/протоколы, особенно для партнёров и динамических датчиков.
- Низкая производительность: Синхронные запросы накапливают задержки при увеличении нагрузки, не подходя для телеметрии в To-Be.

### 5. Визуализация контекста системы — диаграмма C4

![](https://www.plantuml.com/plantuml/dsvg/ZLLDRzj64BtxLsnraW3PlFJKKzeWHGyra5JkfHU3bhOn0P4KIAg9KHImwNxKi1itFRQ5WoAz5g1aqPOSI_eBi_-eyqPSGXGOE45iQsTdthoPURDw52Tkb0pz_jP7Nj3j3tjQ7IR98Fx4SIBtnSvpBpaS7WnZ7NN38D51ijCDVMVGTmF4RCT9h-yTE8y_tduAqzUxNpg-6oSwOjF-OqIyJ7O6GDzwggCu39g0Qgi6lQ45lJCNTCj_nvIPb7AS6xZxazxHbCzpaohp6ztHmfpGr9o8qxqvRojpIajpJ1cDEUZIl39d731JD66qU_meymlbx97JhMAdd4QEN8pO3sdd_3bN08613pV8XwoDrbRdY4lmzpyBXq7FZOwQkXl6OWAv_pRvK0Owzm9vJGjB8ckqrFTRYl-ju9gnputUFmnzpJ0T7DGNV51FBBhKVaKZvfCn_Jd_lbGTr-riqr9igVcHKny375cuyaeZLXMmaPrIvh2q9h1iAx16AynPnJeMI4Ha33nL_1-fGSEyuYobBpVcXtACRi_t0l3zdIO8WnCQ0Yuc1QH2d_XgIPaWJ8lHmWRBn9ohPvyoWIMR9aZ4iJSS91HGbTWpkddFk7DLcSA2PXA8Jo0Z9DZvh1XgGNp0VG-i13FsI5bchyrnen0by918ukuuSr4LmylLk6HyXmRndBALACrFSg74ImeKU6bhKGuuILSWk35piafxyZ9fzlHtNbU3nTlDb3pkfi2bd6wA5hKLj8tvjeJulso-fQc8_WGEbDTGXsp6Lf-vQg9p8YUf6lZOBRe3PTpmgQAF5bDUOpnmZtmT9CZ_JsKT2kq9dj3xW-QCzolDxTYGTYmnvrpQIFebPNMIo1lebfKtDbO6Fm834OU5fbnsTbRb58I9zwtNTHCl38HO9PKvnG8K3R3BCVi0YfzxaJvmOnxFtWklxuKbmS4mFdIqxtfzfxFRmKY_qltYaQiiFBsjBkfxHuHjQbl1d60uy50e696O30ooKIraixjOJVVt-Xh8VbxNx5g6QPUFBLJPhgoUpM7NPZFB6tQLVeBzWyNPfe6Er7CjpyNFQxNOBTX8Kraucs0bXhoWa64LaG5Qcii-DdUVxUsrrJVUymEjMqM6TUGr1L-LkificvQOFZRMeNiOpAbKDwi1sfJTbKdjkD7bMk7L0ebo081TDw_nEgsQQoxQvJQ85LyEUD3D9TsQYngeyed-2rzCQ5R6D2QYYGnWDeKvhucs0tzWoDNEo4Zgdxf7EkWD_Vx_)

# Задание 2. Проектирование микросервисной архитектуры

**Диаграмма контейнеров (Containers)**

![](https://www.plantuml.com/plantuml/dsvg/b5RFRnj55BxxhnXo8H6kVUcf9sXQsgAcChLH9IxLsXxi1U-kjJjEY11I4XDI54GG4XSEBGYkI1itRkmaTlw5sV-8xnjFx7NNRar_99utu_U-xxtllPcF8-M4gkErnERjvvk1hnpNbs6KottW-hLMfov5KwbsTATO39sTGiDLpKwr4ycmXgFILuLQu1NRBSUdYrkHghVSQd7pzgqIJLziFIvwJgHaM4mxBxHnDfSh8KpWhzDPNgpfLtgiBvEVzJb-ztIS7EW-rslS-qDVwW7Me-GWBvAklaxsTAnxs3z9Vab-mjuGvcG_ES36M0_vYKxqbHw8v4ZtOUxhSm5RNvyAFQ0_WTsnFiM2OKVut1VqJ0CMRnYFKTSsRg0wTS_rYUTNVKRNtBT1YNUSx5cqO-p6s3tJCLnYUOQ_006d5moCV_425p_Yyub8zcao_A-IOqJFbNUHG-_vtQ3ZrvrmTptoKBA7WISd6upvBnoFqz_KCHDrPNYzrcE1S0RLseRuBfSJ-3EjnxhJTXyuIkuukt3rIUcHi2koUH0KdmHrMVWwCjn-Xn-2ZWcKb8yG62HxoQ6X6US5eoHxoGlyx-B801MrrB0N6vkf92m_OFTYjgkQOQ1Ko_KROFqMn8vgbcMuxTOaCM8bx782qe3xUoQCc-Az8o9iGo82TbCx8atlVFQiae5HbmovvVXEGtgGFwBUCoOniwK0_GbFhpC5fYQxMQXMAO1t2L4VqGpGnrJ9Kd7di_AYudYGf2WA8-QUsFgyKicBBzr6LSeCBJInv_ZrMO8t9uO5EVuDWTcCPsawoqik30JR3SmsDGfQXuRBo2g9uYGj9iHGoFBDO5PD6Ne1ffUQmQvCRIkgmwRfUcRILtbXfiKRhD1_f8SrSL-pacH2OXayBRVHL93k3CrZQraH2tnZF1aylVUKFHEyWOQT1MRxhXZKoj-KY9KpmtAVKye0mDcn5PC9R8fzRZvVB84ITS9jwROm_sifIEMKTQ6ggAW-9G6tf-m0h2r8Eoz7Ldddp1G6Tt9if3OKE8_XpZAQCesibWQBXaZWESeD_BbHOcqBOBr4b3q2OWPiRos-fYOvImw13S8dS3I4qLClBwPvvyqIPt8-7JjPn4gsC5DKk9lI-8qfZRS4qJT26OcFX8N-bm6zbnUcrPYzT3R76M8J8jG_DMYm3q1cbKxq0-L-vTRUIkoJb7NL3kYo0-nDPSt92LLsHxGxKJClfEUuhRmeRvKpAAfGrrpxtOLXvUwpSzJs-4LAxMOwi53C06_ZxwSNylrlbRqHZDTihufrpabOZyorCx2Z1L4t391_MFnqqm78ew2oiEzHZEomntvwiWF7mqgb19GfX6rdbzTIAGostReCZJZIxuGKnUJOTkC84LxWfsalkycPQ2wa8Q0O13sw0STJewyBr4M5RbjkpCTFooCDuXNvcOasd33Arjy08AHFtL1MdGZyAZjkomtCL3uewEl2V2m-9k-zeoBZPGryOedZUNXhqXi0SsvG_Q-NOkv30I-Sa0D-YSIcmQ7b9U5vYFLDF-28ElTKjkOupRtKz4kSJ3s5sRZ2nAQHG_0u-z2mDxR5qONqOlCz2jK-EFhC1NLKBZwzNuQsdibgEQXz8nK8MaIeu5okbv56V7Wdjsp2o7AIijIRKm3f-ppr0BDhAjidP7jN_TU9sUCq4CL0-2eSXSD0onc040cK8atAxRW0Y1GfLk8AwnknRvwb7JnsUA95P6pvP_ozvQ7i-ujakMH4aJI1-1dClMP5XtPXHPYsn16UMgOXG0AFN9cH99HU23oblBTUPtLtyXpRK_DjdyGGQzNAaNisxEpxYHiOADztP8ARd6sNj8qRV0dF8UJ6RTJaSdjtmhGTKftNic_61ig-iHVRDHlhUIwp5oBsCda2BAU0hzpJ7E8gTQNQON8jDOLCAqKdqBS_5HatSpKXnq99QR5Mn5N6i5nJ5CY3EzcXRnLna9AQAqeFTCkY-vO4vLx-tTDkysUFTl10qfYHC1WXABLzWItHzaeNxUZ1qBF_1wA6kg2qRbnu4DyHHlPDOX3kIYsUKu25i0oA-BRc7jpwtCxkMfauNNPCfgiEcmAqnAxmA2zJgVgUCJPU1ArUhwla9znwNrTE6w0cVDfmmkkK7WGSLdkA9wzdDS1Jm072rJbS3081hL3_o_R9RiO1yDnSlh1lHwWKlX4jLaGeF7rT4chJlKyxcMFr-DGCbVQZ-j19TSLNqOYc4vxob_xF4FYgldi9zVx6pvRfxVt3tVhD-0S0)

**Диаграмма компонентов (Components)**

1. API Gateway - Единая точка входа для маршрутизации запросов, аутентификации и кеширования  

![](https://www.plantuml.com/plantuml/dsvg/VLDVYzf047_FfvZwfA3cvPxwT6qANekbehPzbDKivqAoIJSR3Yc5Euzhhq_tNahx5JnxKfjQ_GgptwYpIH0nS8BepCxy_ipEdYQQAPs60NWd8oyAuqXogKVFUYz77QRv1PivJuIS1AdFOQfrd3nrNSKkskT2JzDncd0rYQIcblOa2jquODA2jHBj1sBiUYUjdaszVTrrGvPehjn3cdPCjOxZ4G8JaglHyoYLFbEpEej5IT-46ec1CgeruAC3zDbZr1N_aF94dp7f1rnHURz8G9cfKQeJGRqZPCF-nnzuRovnWVUuDNFCS06uD3UunGTpPxxYsjp0sN3OQ-5lAjfHwTPSqUcorZXYPgcUlcE1y9cEbDL9CUmJ1M_E-DE2u19Nz6lvNhqVjeXwIy4A_zcZ9YWo2848XHRol4AbebJp5oA9cPvC2vSs0_lK8TrtN9XBSqlVQs9PMn_cC_cwWsDBW1dWXagoCcSLBgdqYkes5HKJHanTDii5U3O0YWhkFlT5ajD_8vHRN9UU5sHmZIkmmyv7C2_yUc_wWoOC1brY-UGuVHvKRl9eljKvueCLRURc6dUu822BSjHrg9aGgFylZUKB3RxKbLcv5Fuf-YigAgD_PC0bHALbD2uNEzy_wjdb6xWiN6Han6BXByBQF78XKBShrhGt4fAyV9tjgWvSUYB4xPnowTEJ-Wy0)

2. Auth Service (IAM) - Управление аутентификацией, авторизацией и ролями пользователей  

![](https://www.plantuml.com/plantuml/dsvg/TLB1RXCn4BtlLmmvDL8RNthYr9930BLII40SLqxMIYnjx9NjfQeG4Ya23XmgyGE04FSei599IVeBupzYx2pGRKIKrSwRdNdlpTX7rd7ZobaEtSEqgsU5LaAvzBXqqtGep0iv5iazgSPvcGcOEbVO-umPVjQPI3SjHwKLPgoLevxEMCzOaNCLs0wiot8vOjt3Wtv8FJizOJDkdJ3ijawdeDeawH83bqgOz84kLSRD-Hud0xN-FhI27QXXgmql4w3VNvPO_92hB1VcJt4DMuHx6lPwKhL3Z9-nmkzuvUV-mh_6XNz7yUK-u3LkGXxN52_z1_n1tzxZ0Xu_Vzfgtv4pEXUdNF59b1iGWYsivQBGLxm90hWawWhNH5q19JPuxI_n5rv1-DSbz51cHySAQwLMGwTDMC9m2o7Ye34GcRIihwsR635ySX9rlqNAzJ_DELOqxPp0Jr9ubIG3aJStrfm7FqMRIwpelS95xPe8GtzeRjJVCObVSEFVDZqml8bplw6D_iVMZgTqLD-4mFdnre7u2-9Q1PvW4d05n_r7qEDEdF7pi87jYIL7GcLqkNu3)

3. Device Management - Регистрация устройств и поддержка протоколов (MQTT, Zigbee)  

![](https://www.plantuml.com/plantuml/dsvg/ZLBBRjD05DtxAovPDL8QRxfYrH9GYo1IWB1X4qtY8R6mPwpnk0WXf3vKM201Oeru_46IDi9DM_SNxlmHTyPk4v9Dix2kJcREuzpPJZLJEeiZQ6trMZ9EfE12znxo_N30Usqcs937X7ZtGZ68ie33IEialU_xYhrj3aCzolfPojL02at7cWCP-qd4XANSJ7KGXNs_jRNPiT3BzbC_PgdcobyMQoPqrlDQnC12mLNlWSn4mDIxZS2vM9XeGAqq1WkiLeVt7j3lbg-wjiT4476rk5C1DK9s9MpiXg9kP_oDCpp5t1oQ8tE0O_EHvgy-5ZZ1A_fEyG9dDEKu0tDSdYBut4uuhTLNn1CbjHp8Q2TWYNRodGg14geCEEblEBcHnNaf3ErdtMu3NeN3FkSDsEjsEsiQiHIXbcgf3WSiC_znhi-8yGZmBux1sHsJ5aKW-vTtoSBtwTl9-b6OZboKHnQ02bbK-OIzViFACdyIqRNBCyMvaxL5ciy4vtWEM01U4t96VrwOB-QJgvPYcnDI_-1vptcqkh_rHl6xZKI4buvgTXEWtD4XE0S58GN95DJ4c4xc963Pr-WMRU8FB9mTkaaCESsdrQtRGskTu2zpZ1CIoKciUZqhiIt7UgvUlthd9Sc1srTHxkc_LqVmcCOheZi1dDi5nKG2BxYoXBRtdSvZ4l6skGYoEFe7)

4. Command Service - Валидация и маршрутизация команд к устройствам асинхронно  

![](https://www.plantuml.com/plantuml/dsvg/PL7DQjj04BxhAQO-sP1ObvnwIckAMvf2I7-kPYrjxQMhNRDQEOHIY1DI2Zsaz5pQLp0ceMhg9Aym-qQPIIIZs8R5myTyFzzeD_V2-IBJqDiPz6msiKOQprCcJ3fuAzrK9J9weaoYYrJ2sFj9_ZIEdJZiZfGV5yCYbownnXEjczWidcXXM70xzwbMmxYtixtFqFitUt4cSYzTtBJgJcWtYdga89IHRl3S5YOLxgYTF6Ie8cn1gme55TBgmES8wBVIgYalwMdf6fGAQH7Kjz3kAzFX6V-4Oopn4fU0LtY3IvpZDLu0teGJUBR_2lh2oqDnrEgi6Ks5LgdmbZq-L7EbNkkIt08lwVyAvu2tDCnn0NX1shDm4axnbl6I4JQz3j_3sOQFiuL_LEI0WLMFr-BZ9_7Gv4UOOKagP-pCUZWFv_T5QcyEygWckNs9eWEfD-xMh8S_QVi_bfmpVCKod1EFIOsbLKpyHKl7uHkzKt8kyMzDMdTcXPes65RVd1L-RoG6giQ7N93EZF0ba3ZVa9l-uuaEstutbYwpkHT-2_RKQEoL6TsVviMKBfcJPRGhJLfa-Wu0)

5. Thermostat Service - Управление отоплением, режимами и расписаниями  

![](https://www.plantuml.com/plantuml/dsvg/RLBBRjD05DtxAuQi6gcDDrsngh0GI1Ifuh6snlQbiHZFHEDnKOMGGYjWaGKI7m1yWWiriiYZlt3dZxWpDacR9WjBSsREuzpSez9mRQf2iEWmZbGnKHAaYL-DGHUAxapy4lHPdaBm89Ufg39WOsCcvSCmrFpTw3GtuogfIj2faeQOerGLuKHmwJGFIfE9F0cZmuCJ1xr-VXmMl3IWmzjkemcz3OA857WkGSUFL2Kphi_tp3f6dsAV3JRHM0yEXknzmEYtLhn5VCfb9a3V9VRWWD0dYkqzFWD9QbLIfZfFG0_T1Nx7Apl56gzmPI_mBzQCFYjS4BJ4Q-PGEjxW71i2MljrCDnAuMQYbJXMftbAYb5tPFxSUNkZdrZRZoJKqhVkfFOPMJVu1rjSsDazOGC22Z3w_AHAH5wEktx_GTQZcuBF-9ktl6z5gMzyhrzTfsllkRGp-udHNOCBYjAu5_R2Njgfj_yG12z0x1hhLaVyPcV4Nz5KbjrSi65qME5lRCcm9J6dT9Usim_-i9Sq_BddrVQpcqkNSEvJDfHlYcqdkJjSdFIRvELSAchqPPDh-_zq8ow8lDuiuldbACaZE0APqQR-0m00)

6. Lighting Service - Управление световыми устройствами и сценами освещения  

![](https://www.plantuml.com/plantuml/dsvg/RLBFQXGn7BxFKyGzTS5sBfuy5HTHS8NYwdd9pFpS3MOoIvAf515qYtfGx1lemHUOIWS6rzPNIDx8Bt4wjEukoq2-vFlp9Rz3OxcsTIcJEqBbiYw8BQrTcVjfgldhWuMmopgh3UcyKfQKFSYhCbr9hW9dtzX2YYoTtDi_2j2BfzEqvCQI1ZIVLEMgKe6p2lh910fSADBp1rMj2gvFzgHOBArGYndfOv7JNJQQzWZheT6OlKaOVeFQG7hCLI59toJrq0ZOeuhjFJp6UJQhCvDhaP4UXmttpPtxTwvnv-xAhzqlrp1yhjnlG9VkWldtxgThiTECnlyvcvmKJQk5oA4p2miML__yelWFzoU8GsBZMkXrheMY_nWN3KmwXhy_mo6OOcVjl_YlMqwM99LazSbHdKbXbh7cyskG3UXrqoVyvIlUr_Fh8KCiTn6BNVhF_WEYX68mFKNDKF1jaZmZkNsdjwgwxz3h41ubjbf192ZS9EnC3v5JtFa6PCG2j_Dd36dQU5FGHghWqa5mPwHvrezD5CEBRT3Yqv3drYE6fmtNMO8yZ19uSI8C70v95PZAlm00)

7. Gate Service - Управление автоматическими воротами и доступом  

![](https://www.plantuml.com/plantuml/dsvg/PPB1RjGm48RlUGgpfwv4DvUUE1LM22IAL54uHuupx5eupifsYYg4r0O9Zhm177Y1B6gaY9Rs5SPlnDXa8yBkOQCPptp__6CVMyUDgql5baVPiYetbGRjicVSGNO6vbmAI1v8BLHT05ixjx6FqjJmzukLTEiwhoqOKMb7FGjHbUb6SHreXzOLIkRfykZmDAJUl3n9IsuTcFHVdSM6QfDaIGGkDPZiILNhWfkBWnKDCEW_PBCm3Xl2sPnzI1ZzHaeiVivreS3iYeTm5kAA7JmzfpfsLkTM69c3cOS3_8PRVuajRl7ED_WBMqP_TtXBgTzupV0dvI_3sMp-do8N0gmzgLPI4EXnZ5WC_of6_0-y3tZ2t617n1uxXjV4k_AD_uJtGMgFx4112SvSdDQvadOTBRtU9TcOtJbxmT--uuCTtuoAmKpGmJPe-IjiIUbZahm2DLtNr0b-3uQflwClCQRp4YC29Ztx0qSEDMp9Tnye_ZFs_YkZQRguYbl2DoJGOq_4lP6oV7W54KJZt923B-CAftT4jnEsLrBp-4AeBrwu9Nfo3BgWL_O7)

8. Surveillance Service - Видеонаблюдение и анализ событий безопасности  

![](https://www.plantuml.com/plantuml/dsvg/TP91RXCn58RtSmgJLIFHpeOLgue8WGH84H5i8y-C8HOpTcHxWX12Qga42nPm0hX2WXeQA9bUuVb6_A-TZc0Qih3Zp_h_z_utFlH1kb1NPN9Bcxoi2oLc8SpztJHrylN1InrcTLPxvN9hWZBX8BTLEY-bOSs-3qMfitHqPt_CwDcJnsabVL0EQ3gorTmQripPFnd1GMgZtFIUhKqXtPizNxk5qYMqkPeejz2vkYq6ax-eQF5WADuc0h_EzH_nGscAKhc-kCK3y0TMxDrVG2ScTUPpfpFbXdn1NsaLZsX9AshYU_f5Iu6beTz0MpeLJ71OnwF1iDV1GXVAZftDbVUMYpzd83foLPTN-a9Rs9pJXiu4VSTsIcjg16q4_l7v1yvRx3zlL57SzRZEIkrdbn6lOdJaEjqZ-UALR2CXo0M7WZK7YiVK8EKdO5GGj4AnCw0BMk9gY-37V8NIxvBagIftpxONT_VekcmmOwU-w4OQ-XPFOC2ZWK7yG9lukTSmhFxRr3Hh7zEb5LJdyIH-R8UvxdrATCc3hI3k7jRrG3sg72fJuAt-0G00)

9. Automation Service - Обработка пользовательских сценариев и автоматизации  

![](https://www.plantuml.com/plantuml/dsvg/ZL9DRzCm6BxdLvYULeasbvqu3Q8993uqhN2EdCHRBHoxSkoX2I4n9k2m0n8IL_WBxMYbG6Zt5rx_8zuuKPTrLAo7odwTv-DvxBt2K6riBaYq6qSgdoZ9f8aVMgDoQhYIyOZf4vwou1wNgR0P8sDZ9iM3CDJqpV2Ocx5DRC5qggH1v31LUJWHLDQSWy9aWYTXj3iug4UldZyBSreOfiEksd22tmP1X0oKIwRZHyhAZEhJ7RgsqRguJthNraWxxFN9su3WRytO0JwXCXDCtmIsmnvE7okoit-263AoIP5gdZ3Thm_WEypSUvZ235Rk0_o6AN5dxXCiO0bJF2XnTTdhRmXhAzY-FCOOI7686zBi6YdF-ysTGGNb04bN15Sh-8bao7-B3BlCqUc8oSmdY9ezyOEr-wVqw3LjBIFdbJTzwGtZtmh-u7O9yrliKXb-n5FVo85D12_6NkL5PqxQWpkfkNDSB63kDIjVL0c_KFTT41moyQzBkL4NV7KNS8Ne2f4DUa7M2YLKI5NpT46R5VslWatyjXBW1wQPGTNS35vxwRvi3xWbNPoq3zaJri7SkVjy7MtkRItTXVj8waT6NZB1ScRqQTslVvK5iWTxcCxcuYy0)

10. Telemetry Service - Сбор, хранение и анализ телеметрии с устройств  

![](https://www.plantuml.com/plantuml/dsvg/VL7DRjGm4BxdASoUkXBTN7hYL5WXE0If43X7JZ9ABJbsP3j54K9gYnOE7E0DK0_S2oMYK7MVOVn6ZBDf8QiAIvR6d_tzp7ZVEcvSMqkstCkMkcwq0kMobo2X1cUwB0Lp90g8xWbLoBO4TkXSOn_4iU6l5vLmXstUMZ25Lew8YqBNSIEv2fAxrfLIvF5oR_SWGA-U9N7DhGCJ_sksQEXj52r9WGi59dkaMrLoq-sucnHZYFjiTXkCZTXipjv4ZDQjtb_QKwvA2MP26x4PWKyqstbyH0oMjhajZCZ1pCC5dk4tNFjZXZ_m7A_nsd_qgzbyoyOwRNW52Uy6YtHpP7JUo1zewoe3wVDaqFpgZmUndlObzWml_Oa_3JPKVS3Ud-1lgbR_D-MAoyw9mYQw4WNfFhm1s81i-XeCF-C5QVTuWUV-FIb_8aiMf6bVKOIV9FusYbw0l6DYMytX6GLTJJiWUk1ENsxdenWJmxlTidpyya3uWckyykze9gFHP2ACWfmokgRXKPur_WeLVWyj3vzfoINQ1rMsjVm3)

11. Notification Service - Управление каналами уведомлений и шаблонами  

![](https://www.plantuml.com/plantuml/dsvg/TP8_RnD14CNx-nJBLR54SWqLLO89K0129DJMtjsGhBItUze_ZYA418a4GYaeQAX2InaRB1cCpLUO_KRCdbV8sEQgrJkzttipk_lMSUDy8xDRGbNIry1EdMljtQ8m_6plHBXJNteBfjBAWN9xbMwALd8LFRlMrLAKHV_ExhCelNZok6YuTM186lHrqseLFMtaPtqYSA703EvfhsfkpdUKTkAbgBWJMXs16OeARhFywOhAafptsAkCqVUN-e_v4LUr1BDkJd9E-aFDTWw7v6D7lhIL4IMONlo1rpWAR_06HxW85_WJRrYun35Ey3iky1VEw3J7AVx8Usi573Iq2GU7waIeMFmu2MofB6ExZAyTVqR0URXYuIqT5XJxuR_i6gGOWZa_g7dhki7k9uKbQON-cQWNXFeMvmZlS1e-KWPx80oKt5ApupCXXQQGrrds7EJsrMsCWv-wUfCLwjRcaRXktkoFrzJnTsJXE6uv6RTM6PJfXKJV5mgSXSlmFaLEOelOuOg0r835UsC7tkcceyILT3TjAM8VLEqR-GS0)

12. Billing Service - Управление подписками, оплатой и модульными комплектами

![](https://www.plantuml.com/plantuml/dsvg/ZPB1gjD058RtUOengrlmDfkxSdMzGLIu5sgBwp19XdHWCXDc9eg8O8leqeKRLxhm1T9gfAssVOMJD_9C6akmNHW8pFd9-Vv_picriLJRCXSal8f2bHTACccZ6ou4braqOVe5JvXtZyj4b2aZKsiByo08D7qvpBYTbd5fc4wKjDWsJ5GU589A1xmqDXKy3iAhov6Jdj_T1ZarbkcWRpKiy5lF2v50kMGwkb6bJAb-TH4VCdGHxXE_2qKwnH-Grnx1vyZws_A4obGmtMlf51-bnufSF1mz7RWpV855ynOgMC2kcSC6AW9x-0KL5ZNyn7Vj3_xnC6Li4iqBovMyev9chT6afv9EFhYrFjzWt_ei4Lx35bPG4_IeK5mrxw22tx0wSTAiKDe-aXcNxlhZjYI7sb57ojXCiycpszRZKqkkdK_p7h4VYRjKym6bEUnWYVmtdZTcucHCvwy4Nn65VGxPZGRB7x17zWnF6mGwsjdkVlR_2tSsMHHtVuDZV8PjkvVlFKepGz1nPpjOkr7WUf5tpMHQvk8F)

**Диаграмма кода (Code)**

1. API Gateway

![](https://www.plantuml.com/plantuml/dsvg/bPBHJi8m58RlznJdSYZZ0NPX8CCWYHT6Z3V6aBeTMKFNZlOK9CHtjsktPIx4n9kMl_tFT_uUDZV4DDbAGAOAt2uvssbMRHTFw-sA4PxOESe5CmOsg8-euH81950hJIbmILxjkBoNRi4KRjms2y9TtSAceSUJyBkqLAYJTF8xYbmnwa-M8pmmMGZKw_xWuktX-1aF5Wt56Wy1dYdd-oBF2CbQIui1NjK2AvHahfCJE3B12qPAkxmBI-Lhf__NTrZQ3IPdUOaEcpNx8pjZOBOsV55xb34rAnZINEucyA6K63n6MS8bDpKZH-YmkZarALIiVWjrxs7pzCuUkxLikLFu8tcVhkTZmKqcE4fouRsQ1UaRh93YFPxxo8FUcrzNqsQs5blbEux-dIIv6mqk1MlGNF6DPj4xX-N1sB-dzuIlrL-Em2daIXBZqaHpb8MjHFG3)

2. Auth Service (IAM) 

![](https://www.plantuml.com/plantuml/dsvg/jLBFJhj04Bxp57E4jlmUWCClLKbiZIQcI3mOqsnXn8tBRfrPwi7uxi9sozBqx97lppVVpB9aAyXshO8RK-Csbw8XqMwlElk-BP0EiiAeKe8P1cX0aE0x0aXXRyXc8BNjl-PG33bn4lr4KGyXlOaAdUT1QD5uqnpkJIDrt36I5YqkO2-OlmpLm9QaRXA8PsLFBW2932NEiy56iaLoDd1ySkI7QQ7TIkXQ8O5izmfRr9Ol2gH0Hg57CfXjmjSVr7FqBMeaOV7k-SafrlbmiyGdXWr2bMbLpk3bTQ1Srahm8r8hcQNHaxI-w0YFLNV6g11Ve6CBQmXzVhthBy2Vwbz-VNn2SK0lYncFOJCF97uNUn9Oyu5XraaMvfKyxh7EJxz92gK_RUQj3jnC5nqYfg-Pfl_FRfD1nyWNahFzl6QqUKt9pbyPRONK72rHrrsheby0)

3. Device Management   

![](https://www.plantuml.com/plantuml/dsvg/nPAnRi8m48PtFyMDWGeU84D5HJem8D72L8JGuLo3rSIEx0jIHNdt1bz8gUZGgLsC_T_n_Jx_cGH6pqrLmjJbjCqC5XwhRKO7esaxHui5LMHPwH930D55zd1K07VmJ8K9J5vgIHv_O2Z7GMoPEcj9yy8xTjgLITrj8B0tjXYearB6ClbNr0INjeSSQ-vjEaR7dsNG_c40vBtpiRuacsV8cEJj0XNMQu5lUl3n58raaldJQdKnC5LTnYd3ttY_c697z5_kNORE6dPYCG91XnJM6ocByPxqsvAHcv18a8jcLvgmVpoGvOJEAmpZuORVtNsMfUVhnltglQQqYpmAWkwbbl3z-ngDxc-U98KcK53NGqYZA6rTEyjeR53N4O_77p-nljvUIIY_xv-GpPkgL9y0)

4. Command Service 

![](https://www.plantuml.com/plantuml/dsvg/RP71Ri8m38RlUGeVsHXxW1mc9dhXXhPfbscglCHK5KbJEGaIGhpxQ737AhWbzkV__nClOq9EsJjO1KjrrMB3wEjLy1uxMxyJxrj3oZYC4QIwuM0eni1mL00BsADhBQR06Xu_ntFfSCY9Xh9ClfNxkJK74P76p7ZxHpsean97aHEh-NYdLpCCpt8aNbVGTka99Whm4uAxoapi9NNFmMPJqkrmkyFdZHIAKK77S0cveNJ7viP1OguhFT3b_77eIKDCt7RDvULuS06j1e_zrwN-VOQ9jsZeU1eqRpvwiNZvznSQSgHudve-LKWPdIAWnys9rdLiIfKjHhMapcRlr2y0)

5. Thermostat Service 

![](https://www.plantuml.com/plantuml/dsvg/TL5DQy904BtdLymnAdfeRpaKIrheeOT2SYj5fjanMToFC3jR4F6_TusHQB6NyEQzj-zbPzT1a2LQ0wLNj7dHs3BQJTqHMvyqsLJ4FxgXh34O0an2wPsmDuOO3Xd04ZfqAaq5p2VJsvaRTEDRtIHrFFX-6fEmW8ga9jiJeqIcN1A6hV4eZm-px9XDpRUXOstZNOXswDtXTeUhSYI6xBEtzDOca3TMmNmShgAl_sX8NS1ptvjzrNIaeg4yZ03c5sesk3xYjz6XgycG9U5zhb0GBFQVGLYxzaix8TvYGuVZLTybPEog15bgRQa0IT_L2Gx2grD_wPHnzmcMowSx6oh0eiEMmh-7RkzUG0oJUGgwvnJMRKiSiXi-6QVh5O1fZJebhicfQ4ts2m00)

6. Lighting Service  

![](https://www.plantuml.com/plantuml/dsvg/TL1DJm8n4BttLynnmU0Fs8D1ruC7OapmHWWPss6fzCDqMX93-EzskqK9wgdjUs_UUzCvHmmnMGETLxHvrDW7j9k5xdTHktwpf73GaeGqo0ndkFCk1cyC1JWAW1diqAdyQc5wbZoDI65PagFCBOTpuNijCtm3z-ezSNm8muGZviRGWGne5oVY9AuYgr_DazvniYLmZziztdOLACQZjlFMvaiZhO9fVLmO_vI1urX7Hdt0I8LeIkTdj0GSGywV5CrBUZEQTwzao58Cdut2Y63nOpMgrhayXIrAEfwkishCuDbMqmAK3Rc5rRhSXga__dask_lr5srETjWJ_pTmiMCBYRFm0laMP0xhxYpcv5IoHdm1)

7. Gate Service  

![](https://www.plantuml.com/plantuml/dsvg/RP3FQiCm38VlUGeTqvRk0NmO7IbiOuCDjbifGNNKnCH_YkKKGkcxpt5oyCPkbdwVFqlUSK0V1gEXSWtLUuMjHrC_Ow3wY_nLIIgaHcQOMfMpmJkjoSEj0DX2XxQ9bO3r5B_CLKfGIcAEmLCwlBjMoHXiuED2TeBBLN4l5dTsUH5BPtamoTpZkSU7QcaanynMpfXuAALfOBqKcJHxE4atK7Ka-pSQovv6uE2LRLTmSawdz7CuQSNTDsao5FnODXWG35uECtfKDf0_ewJRFNic-XRzwrv0P6OPUQEOLPnQmE4u6wPBVxvnkttyjRq0WnPRul_0V2C10qSgRqKaJIFWYbh5wME-8ziCHXS_)

8. Surveillance Service 

![](https://www.plantuml.com/plantuml/dsvg/VL3DIiD04BxdAUQOLje7o44ggQ07eL3n8bAccscwT6Utx4uAiVZk9hiLrw9Umdu_tpUJMGH1BnqRg5r3cwN6rYDlrfq_aJO6hQBDcln9AogKmH0WbsfdnJjZoCEv09Z17cqpe0gckUqXiT5nz4vH26xqlEY6tEgB6EGRM8idv2YK2lbn2ThAfFWeikbvxVTevMpeECu-uEw0ypeHgJTvQySyF4h53Kml82l_kG-SO_BEekdVwSc9ThRSUMI2rxTjBpI1wVs9h4JRgjiQ7VQHA6dy9ZLVFk9BxND_f0g2U6tRH6Yc8CZ72cHupaSyHl-uzsns--inAc2qs5Bu9tZzenLqOGXSiQCnRLn1IvOyoc1Qa6qwDfy0)

9. Automation Service  

![](https://www.plantuml.com/plantuml/dsvg/RL7BRi8m4BpdA_OOKj4FoA420L9xwQ5y0DhQYsjXhv4Vg5BLVw_Z618LBidkp7XcPAz2H1-JDR1naWvRZSgZFQnJT1QZTdpOaxzeGOqm609Cn8wLPeAV1c09NyZIaE-XcmIl8rPudmo5p7xa_tWmmq-m-oQH8Wre6xrMYZo4FB1QDBzDZRnph9d2SKYsX9xmUCBdJGMAzQZTNOXZIyCNkhBCZASosR7KkQ1962aRIJq4jk8wNMl1ftEcYFV4SkEipJcji1AwkYnkxBkB-gW55YSU5kZcsBygjSJRjWVDiSot8dtDB-XQZD0niMYBoTshB9Sl3-wjXrmG5OM71-RtqKCAMLQHkI1JU3uRdTaLiKpMD7y0)

10. Telemetry Service  

![](https://www.plantuml.com/plantuml/dsvg/TL5DJyCm3BttL_Yu5Mq_80SqM950WWDiueBGP5AlL4lIBH-Lgch_dNnK8mYufFNpy_EplJ8MjNLImBghQLUrs6YKkoq9acJriDkGxbjE1HTe35pmTIS4STjf60k01NoYgWLf1kM5Sf-Wc3QUYGtvz2RzFU8GKrSmALLeSLRx1oGUtupLhMhUMsL9xv7JU9uNvo8paNUOBF1E6IUZXmFk3xXS9o2rITpGvQudPMSKNYXZa6ddzYRT-iChcfDOLhTHQOCzFP4toCrCnY-KAPx7_BCZFTme58CDb5C88GqqX_A5Z1Fsks6gX36MLXHs_L0ny9D7P3iSYKtL4NX5uJoIRIPe_N6NnUBwzwOOI5H-FlDVnO_v6JZZgHcMI9Dd5i_g2IjIjPEY-080)

11. Notification Service  

![](https://www.plantuml.com/plantuml/dsvg/TP71Ri8m38RlVGeV2umzG0yJ6o2D0zCqTficvBMcH3H95Jj82F7k2sccTQYxLExlp_v_jpCMTE9r0tDRqNQXi7QejozMr4wLACgQxORSKPMKbGqoGx-rHeCrEJXd05FOewaQSWMC-ynpfqP2IBSD2WNaFPLBKoj3eJk13PdgCQ2IowabO77Ar7VWcTng0Sh8ABja0ocIGqfHMiDUnnW7t1tmVfw4wD6nooCPoUdwX75ywQt-conkdS1Ro4PkJSnOKvxk-CtOeaFDeB7zwAJF49VS3aiwNqO9YujU_LUZU9-BJUg0S_9SBOhhrR5-ijMfI1FNWQ6_C9q-37wN0dGa-D-fcvCBy1pe6xKF_Y0pCfNNJVOD)

12. Billing Service

![](https://www.plantuml.com/plantuml/dsvg/RP4_JyCm4CNtV8eR-t-0pGCgfH8m85MqpDKrkGPBjXDyPoI4-EuuSIDCbIMIx_tythjupO9UWZNmq5Hqt6giFThZHXkZNNtSa__K9HMbGMQuJ5_GOKqUlWk09RoZgmnv1REB_9G6lSZXbEXEtuSJbrwteXkNfXqqXvrlIcBUuPSb9nEqJN02PzEWtDui833vvore9zFYfyYh35b3bUeKK_Z3hBQRtZYfUUnar2mdykNcyDPMA7H0hy_dxEu2MeCEM7piCEt9HtBa8_jARUCbpu5PcltbfVCGqPEgGo_dcA-6zVzvL_UYGBIbrI5-Eh-h5rakxwx_Z0BRYpp6ZYsk872anwHuPUYke4wb8hecLmLhYby0)


# Задание 3. Разработка ER-диаграммы

![](https://www.plantuml.com/plantuml/dsvg/dPHBJXjD483tFaNjVllN8CJMYY8Y328YjXnmiiW6bQSBJqdz67NNG13c33b3hf1DSWpdHfaUFAPjPuYI5QsgJpLVFV1n4FHI6GsdbzSZneL7qoChBFVm8P27Xnx0__1s14DWAz2VNWpgo1dx81CqL8U3UBQBEdXga7KQc688TywhJGpw1OOY5hXqcf9m5SWVeZ9i1xt7NYjmxWnr2BnHobC8wTTYZMjMBNTs0UAQ7jAI8xhblAlexBvCfQGWRrmGb0noDEGnGbU2KeK4SrQpfKDtSnF_HcJgdRZSwGGQlv_DClZ4YparIE4CxSd6VbFPiLELxfBTcZxqt_6YaFgLmJbXV4HcH27tN0exkq6J-ZFIP4ZyVSSdFgAkjZOyGi6T8TdApCbd8FHPcXcoeI1eofgHzbt7LHpyNilhVQHDdpXZqAeEfHEZjaQVGJttPkReqSIr62nVFUMpDVUwI-l5e_aRvwjglXbqX_XKeqtCvnWupw3qPBWowxloCaAX7SDJg_QZ-rU8kV0j7R9zUWp-r9jfRcitlJwvjBU94xxX75_eRUSaK9EN3AfIeJGYOme15y_8F-qZAlq7gw-hRp-_hBwlVa3_adHZ5Gekmw0NALWk3mxSmzClnn3SdGtGFnfE1hqOQRFD0cC-TrQGDqmJRwdalsC82xBaKMY7V7IHN0-jnkQadLs4wDoV3CUx5TlJ7eAddFYsBPUefr0Wgtv7fDTMOmMsK9fet9RBPpUskQuKXMXsj5qmNV6-t76jKHdz2m00)

#### Текстовое описание ER-диаграммы

**Сущности и атрибуты:**
* User: Пользователи с ID, именем, email, ролями. FK отсутствует (корень).
* Home: Дома с адресом, ссылкой на владельца (FK user_id).
* Device: Устройства (типы, статус), принадлежат дому (FK home_id).
* Module: Модульные комплекты (название, описание).
* Telemetry: Данные (значения, типы), от устройств (FK device_id).
* Command: Команды (действия, параметры), от пользователей к устройствам (FK user_id, device_id).
* Subscription: Подписки SaaS (планы, даты), для пользователей и модулей (FK).
* Notification: Уведомления (алерты), отправляются пользователям (FK user_id).

 **Связи:**
* Один пользователь — много домов/устройств/команд/подписок/уведомлений.
* Дом — много устройств.
* Устройство — много телеметрий/команд; многие-ко-многим с модулями.
* Подписки включают модули (N:1).
* Это обеспечивает нормализацию и поддержку SaaS (модули, подписки).

# Задание 4. Создание и документирование API

### 1. Тип API

Для взаимодействия микросервисов в экосистеме умного дома я выберу **комбинированный тип API, включающий синхронные REST API и асинхронный event-driven API (на основе событий)**. Это решение оптимально для данной системы, так как оно сочетает преимущества обоих подходов: простоту синхронных вызовов для чётко определённых операций (например, аутентификация или оплата) и реактивность асинхронных событий для обработки телеметрии, команд и уведомлений в реальном времени, что критично для IoT-систем.

#### Объяснение решения:
- **Синхронные REST API:** Используются для запросов, требующих немедленного ответа (например, от API Gateway к Auth Service для проверки токенов или от Billing Service для обработки платежей). Это обеспечивает простой и предсказуемый интерфейс с методами CRUD (GET, POST, PUT, DELETE) поверх HTTP. Формат данных — JSON. Преимущества: лёгкая реализация в Go с Gin или аналогичными фреймворками, высокая совместимость (стандартный веб-API), подходит для клиентских приложений (веб/мобильное). Недостатки: блокирование при высокой нагрузке, поэтому используется только для синхронных операций (около 30–40% взаимодействий).
- **Асинхронный event-driven API:** Основан на событиях и шине сообщений (например, Apache Kafka или MQTT для IoT-устройств). Используется для publish/subscribe (pub/sub): микросервисы публикуют события (например, "температура изменилась" от Thermostat Service) и подписываются на них (например, Automation Service реагирует на триггеры). Преимущества: высокая масштабируемость (не блокирует, динамическое добавление устройств), реактивность (миллисекундные задержки для команд и телеметрии), поддержка протоколов вроде MQTT/Zigbee для устройств. Недостатки: сложность отладки и управления состоянием, поэтому подходит для асинхронных потоков (около 60–70% взаимодействий, включая Telemetry, Command, Notification).
- **Почему комбинация?** На основе целевой архитектуры To-Be: система требует асинхронности для IoT (как указано в доменах и диаграммах), но также хранит синхронные API для административных задач. Это балансирует производительность, безопасность (трансформация через API Gateway) и поддержку новых модулей/устройств (включая интеграцию с партнёрскими протоколами для динамичного подключения устройств).

#### Примеры из системы:
- Синхронно: API Gateway вызывает Auth Service для логина (REST POST /login).
- Асинхронно: Command Service публикует событие "command-sent" в Kafka, которое подписывается Thermostat Service.
- Интеграция: Все запросы проходят через API Gateway, который route-т синхронные как REST, а внутренние микросервисы используют события.

### 2. Документация API

<details>
<summary>API Gateway (Swagger/OpenAPI)</summary>

```yaml
openapi: 3.0.2
info:
  title: API Gateway
  version: 1.0.0
servers:
  - url: https://api.smart-home.com/gateway/v1
paths:
  /authenticate:
    post:
      summary: Validate JWT token
      parameters:
        - name: token
          in: header
          required: true
          schema:
            type: string
      responses:
        '200':
          description: Token valid
        '401':
          description: Invalid token
  /route/{service}:
    post:
      summary: Route request to microservice
      parameters:
        - name: service
          in: path
          required: true
          schema:
            type: string
        - name: body
          in: body
          schema:
            type: object
      responses:
        '200':
          description: Routed response
components:
  schemas:
    Response:
      type: object
      properties:
        status:
          type: string
```
</details>

<details>
<summary>Auth Service (Swagger/OpenAPI)</summary>

```yaml
openapi: 3.0.2
info:
  title: Auth Service
  version: 1.0.0
servers:
  - url: https://api.smart-home.com/auth/v1
paths:
  /register:
    post:
      summary: Register new user
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/User'
      responses:
        '201':
          description: User created
  /login:
    post:
      summary: Login and get JWT
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/Login'
      responses:
        '200':
          description: JWT returned
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Token'
components:
  schemas:
    User:
      type: object
      properties:
        username:
          type: string
        password:
          type: string
    Login:
      type: object
      properties:
        username:
          type: string
        password:
          type: string
    Token:
      type: object
      properties:
        jwt:
          type: string
```
</details>

<details>
<summary>Automation Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Automation Service Events
  version: 1.0.0
channels:
  /automation/trigger:
    subscribe:
      message:
        payload:
          type: object
          properties:
            condition:
              type: string
  /automation/action:
    publish:
      message:
        payload:
          type: object
          properties:
            command:
              type: string
  /automation/notification:
    publish:
      message:
        payload:
          type: object
          properties:
            message:
              type: string
```
</details>

<details>
<summary>Billing Service (Swagger/OpenAPI)</summary>

```yaml
openapi: 3.0.2
info:
  title: Billing Service
  version: 1.0.0
servers:
  - url: https://api.smart-home.com/billing/v1
paths:
  /subscriptions:
    post:
      summary: Create subscription
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/Subscription'
      responses:
        '201':
          description: Subscription created
    get:
      summary: Get subscriptions
      responses:
        '200':
          description: Subscription list
  /payments:
    post:
      summary: Process payment
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/Payment'
      responses:
        '200':
          description: Payment processed
components:
  schemas:
    Subscription:
      type: object
      properties:
        userID:
          type: integer
        plan:
          type: string
    Payment:
      type: object
      properties:
        amount:
          type: number
        method:
          type: string
```
</details>

<details>
<summary>Command Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Command Service Events
  version: 1.0.0
channels:
  /commands/send:
    publish:
      message:
        payload:
          type: object
          properties:
            deviceID:
              type: integer
            command:
              type: string
  /commands/validated:
    subscribe:
      message:
        payload:
          type: object
          properties:
            command:
              type: string
            valid:
              type: boolean
```
</details>

<details>
<summary>Device Management Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Device Management Events
  version: 1.0.0
channels:
  /devices/status:
    publish:
      message:
        payload:
          type: object
          properties:
            deviceID:
              type: integer
            status:
              type: string
  /devices/error:
    subscribe:
      message:
        payload:
          type: object
          properties:
            error:
              type: string
```
</details>

<details>
<summary>Device Management REST (Swagger/OpenAPI)</summary>

```yaml
openapi: 3.0.2
info:
  title: Device Management REST
  version: 1.0.0
servers:
  - url: https://api.smart-home.com/device/v1
paths:
  /devices:
    post:
      summary: Register new device
      requestBody:
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/Device'
      responses:
        '201':
          description: Device registered
    get:
      summary: List devices
      responses:
        '200':
          description: Device list
components:
  schemas:
    Device:
      type: object
      properties:
        id:
          type: integer
        type:
          type: string
```
</details>

<details>
<summary>Gate Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Gate Service Events
  version: 1.0.0
channels:
  /gate/command:
    subscribe:
      message:
        payload:
          type: object
          properties:
            action:
              type: string
  /gate/telemetry:
    publish:
      message:
        payload:
          type: object
          properties:
            status:
              type: string
```
</details>

<details>
<summary>Lighting Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Lighting Service Events
  version: 1.0.0
channels:
  /lighting/command:
    subscribe:
      message:
        payload:
          type: object
          properties:
            brightness:
              type: integer
  /lighting/telemetry:
    publish:
      message:
        payload:
          type: object
          properties:
            status:
              type: string
```
</details>

<details>
<summary>Notification Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Notification Service Events
  version: 1.0.0
channels:
  /notification/send:
    subscribe:
      message:
        payload:
          type: object
          properties:
            userID:
              type: integer
            type:
              type: string
  /notification/delivered:
    publish:
      message:
        payload:
          type: object
          properties:
            status:
              type: string
```
</details>

<details>
<summary>Surveillance Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Surveillance Service Events
  version: 1.0.0
channels:
  /surveillance/command:
    subscribe:
      message:
        payload:
          type: object
          properties:
            action:
              type: string
  /surveillance/events:
    publish:
      message:
        payload:
          type: object
          properties:
            detection:
              type: string
```
</details>

<details>
<summary>Telemetry Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Telemetry Service Events
  version: 1.0.0
channels:
  /telemetry/data:
    subscribe:
      message:
        payload:
          type: object
          properties:
            deviceID:
              type: integer
            metrics:
              type: object
  /telemetry/analytics:
    publish:
      message:
        payload:
          type: object
          properties:
            results:
              type: object
```
</details>

<details>
<summary>Thermostat Service Events (AsyncAPI)</summary>

```yaml
asyncapi: 2.0.0
info:
  title: Thermostat Service Events
  version: 1.0.0
channels:
  /thermostat/command:
    subscribe:
      message:
        payload:
          type: object
          properties:
            action:
              type: string
  /thermostat/telemetry:
    publish:
      message:
        payload:
          type: object
          properties:
            temperature:
              type: number
```
</details>

# Задание 5. Работа с docker и docker-compose

Перейдите в apps.

Там находится приложение-монолит для работы с датчиками температуры. В README.md описано как запустить решение.

Вам нужно:

1) сделать простое приложение temperature-api на любом удобном для вас языке программирования, которое при запросе /temperature?location= будет отдавать рандомное значение температуры.

Locations - название комнаты, sensorId - идентификатор названия комнаты

```
	// If no location is provided, use a default based on sensor ID
	if location == "" {
		switch sensorID {
		case "1":
			location = "Living Room"
		case "2":
			location = "Bedroom"
		case "3":
			location = "Kitchen"
		default:
			location = "Unknown"
		}
	}

	// If no sensor ID is provided, generate one based on location
	if sensorID == "" {
		switch location {
		case "Living Room":
			sensorID = "1"
		case "Bedroom":
			sensorID = "2"
		case "Kitchen":
			sensorID = "3"
		default:
			sensorID = "0"
		}
	}
```

2) Приложение следует упаковать в Docker и добавить в docker-compose. Порт по умолчанию должен быть 8081

3) Кроме того для smart_home приложения требуется база данных - добавьте в docker-compose файл настройки для запуска postgres с указанием скрипта инициализации ./smart_home/init.sql

Для проверки можно использовать Postman коллекцию smarthome-api.postman_collection.json и вызвать:

- Create Sensor
- Get All Sensors

Должно при каждом вызове отображаться разное значение температуры

Ревьюер будет проверять точно так же.


