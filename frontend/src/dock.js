import React from "react";

function Dock(){
    return(
        <div id="dock">
        <div className="content">
        <ul className="clearit">
            <li className="first"><a href="https://bangumi.tv/user/ychz">oscardoudou</a></li>
            <li><a href="https://bangumi.tv/notify/all">提醒</a> | <a href="https://bangumi.tv/pm">短信</a> | <a href="https://bangumi.tv/settings">设置</a> | <a href="https://bangumi.tv/logout/07215a94" target="_self">登出</a></li>
            <li className="last"><a href="#;" id="toggleTheme" /></li>
            <li className="last"><a href="#;" id="showrobot">&nbsp;</a></li>
        </ul>
        </div>
        </div>
    )
}

export default Dock